"""Task 2 - parcel classes and the Hub class for Vaigai Parcel Service."""
import math
import re

MAX_WEIGHT_KG = 30
PARCEL_ID_PATTERN = re.compile(r"VPS[0-9]{4}")     # "VPS" + exactly 4 digits (0-9 only)

# Allowed status changes are data, not if-else code: one place to read and change them
NEXT_STATUS = {
    "BOOKED": "IN_TRANSIT",
    "IN_TRANSIT": "OUT_FOR_DELIVERY",
    "OUT_FOR_DELIVERY": "DELIVERED",
}
RETURNABLE_STATUSES = {"IN_TRANSIT", "OUT_FOR_DELIVERY"}


class InvalidStatusError(Exception):
    """Raised when a parcel is asked to make a status change that is not allowed."""


# AI-assisted (Claude), checked by me
class Parcel:
    """Base class for every VPS parcel: validates input and works out billable weight."""

    service = None                                   # each subclass sets its own service name

    def __init__(self, parcel_id, sender, destination, weight_kg):
        self.parcel_id = self._check_parcel_id(parcel_id)
        self.sender = self._check_text("sender", sender)
        self.destination = self._check_text("destination", destination)
        self.weight_kg = self._check_weight(weight_kg)
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    @staticmethod
    def _check_parcel_id(parcel_id):
        """Return parcel_id if it is 'VPS' followed by exactly 4 digits, else raise ValueError."""
        if not isinstance(parcel_id, str) or not PARCEL_ID_PATTERN.fullmatch(parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id} (expected VPS followed by 4 digits)")
        return parcel_id

    @staticmethod
    def _check_text(field_name, value):
        """Return value without surrounding spaces, or raise ValueError if it is empty."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid {field_name}: must not be empty")
        return value.strip()

    @staticmethod
    def _check_weight(weight_kg):
        """Return weight_kg if it is a real number with 0 < weight <= 30, else raise ValueError."""
        # bool is a subclass of int in Python, so True/False must be rejected explicitly
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Invalid weight: {weight_kg!r} is not a number")
        if not 0 < weight_kg <= MAX_WEIGHT_KG:      # also rejects NaN (every comparison is False)
            raise ValueError(f"Invalid weight: {weight_kg} kg (must be more than 0 and at most {MAX_WEIGHT_KG})")
        return weight_kg

    def billable_kg(self):
        """Return the weight rounded UP to the next whole kg, with a minimum of 1 kg."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return the charge in rupees; every subclass must override this."""
        raise NotImplementedError(f"{type(self).__name__} must define charge()")

    # AI-assisted (Claude), checked by me
    def advance(self):
        """Move BOOKED -> IN_TRANSIT -> OUT_FOR_DELIVERY -> DELIVERED; else InvalidStatusError."""
        next_status = NEXT_STATUS.get(self.status)
        if next_status is None:                      # DELIVERED and RETURNED have no next step
            raise InvalidStatusError(f"{self.parcel_id}: cannot advance from {self.status}")
        self._set_status(next_status)

    def mark_returned(self):
        """Set RETURNED; allowed only from IN_TRANSIT or OUT_FOR_DELIVERY."""
        if self.status not in RETURNABLE_STATUSES:
            raise InvalidStatusError(f"{self.parcel_id}: cannot return a parcel that is {self.status}")
        self._set_status("RETURNED")

    def _set_status(self, new_status):
        """Change the status and record it in history (the only place status is changed)."""
        self.status = new_status
        self.history.append(new_status)

    # AI-assisted (Claude), checked by me
    def to_dict(self):
        """Return the parcel as a dict for JSON export."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,             # kept exactly as given (12.0 stays 12.0)
            "charge": self.charge(),
        }

    def __repr__(self):
        """Return e.g. StandardParcel('VPS1001', 'Madurai', 2.5 kg, BOOKED)."""
        return (f"{type(self).__name__}({self.parcel_id!r}, {self.destination!r}, "
                f"{self.weight_kg} kg, {self.status})")


# AI-assisted (Claude), checked by me
class StandardParcel(Parcel):
    """Standard service: Rs 40 + Rs 20 per billable kg (the only place this price is written)."""

    service = "standard"
    BASE_FEE = 40
    PER_KG = 20

    def charge(self):
        """Return 40 + 20 x billable kg."""
        return self.BASE_FEE + self.PER_KG * self.billable_kg()


class ExpressParcel(Parcel):
    """Express service: Rs 60 + Rs 30 per billable kg."""

    service = "express"
    BASE_FEE = 60
    PER_KG = 30

    def charge(self):
        """Return 60 + 30 x billable kg."""
        return self.BASE_FEE + self.PER_KG * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile service: the standard charge plus Rs 25 handling."""

    service = "fragile"
    HANDLING_FEE = 25

    def charge(self):
        """Return the standard charge (from StandardParcel) + 25."""
        return super().charge() + self.HANDLING_FEE


# Look-up table instead of an if-else chain: adding a service means adding one line here
SERVICE_CLASSES = {
    StandardParcel.service: StandardParcel,
    ExpressParcel.service: ExpressParcel,
    FragileParcel.service: FragileParcel,
}


# AI-assisted (Claude), checked by me
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Return a parcel of the right subclass; the service name ignores case and spaces."""
    name = str(service).strip()                      # " EXPRESS " -> "EXPRESS"
    parcel_class = SERVICE_CLASSES.get(name.lower())
    if parcel_class is None:
        raise ValueError(f"Unknown service: {name}")
    return parcel_class(parcel_id, sender, destination, weight_kg)


# AI-assisted (Claude), checked by me
class Hub:
    """A VPS hub that stores parcels by parcel_id, in the order they were added."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}                           # dict keeps insertion order (Python 3.7+)

    def add(self, parcel):
        """Add a parcel; a repeated parcel_id raises ValueError."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with this id, or None."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return the parcels going to destination, in the order added."""
        return [parcel for parcel in self._parcels.values() if parcel.destination == destination]

    def count_by_status(self):
        """Return {status: number of parcels} for the statuses present in the hub."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return the sum of charges, not counting RETURNED parcels."""
        return sum(parcel.charge() for parcel in self._parcels.values()
                   if parcel.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())

    def __repr__(self):
        return f"Hub({self.name!r}, {len(self)} parcels)"
