"""Task 2 - parcel classes and the Hub class for Vaigai Parcel Service."""
import math
import re

MAX_WEIGHT_KG = 30
PARCEL_ID_PATTERN = re.compile(r"VPS[0-9]{4}")     # "VPS" + exactly 4 digits (0-9 only)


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
