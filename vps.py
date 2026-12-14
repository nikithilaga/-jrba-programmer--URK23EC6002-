"""Task 3 - command-line tool for Vaigai Parcel Service."""
import csv

from models import Hub, make_parcel

HUB_NAME = "Tiruchirappalli"
FIELD_COUNT = 5                     # parcel_id, sender, destination, weight_kg, service


# AI-assisted (Claude), checked by me
def load_bookings(path):
    """Return (hub, rejected): a Hub of valid parcels and a list of {"line", "reason"} dicts."""
    hub = Hub(HUB_NAME)
    rejected = []
    with open(path, newline="", encoding="utf-8") as bookings_file:
        reader = csv.reader(bookings_file)
        next(reader, None)                           # line 1 is the header
        for row in reader:
            # reader.line_num is the file line just read, so blank lines are still counted
            line_number = reader.line_num
            if _is_blank(row):
                continue                             # skip empty lines without rejecting them
            reason = _add_booking(hub, row)
            if reason is not None:
                rejected.append({"line": line_number, "reason": reason})
    return hub, rejected


def _is_blank(row):
    """Return True for an empty line (csv gives [] or a single blank value)."""
    return len(row) == 0 or (len(row) == 1 and not row[0].strip())


# AI-assisted (Claude), checked by me
def _add_booking(hub, row):
    """Add one CSV row to the hub; return None if it was added, else the reason it was rejected."""
    values = [value.strip() for value in row]
    if len(values) != FIELD_COUNT:
        return f"expected {FIELD_COUNT} values, got {len(values)}"
    parcel_id, sender, destination, weight_text, service = values
    try:
        weight_kg = float(weight_text)               # "12" -> 12.0 (kept as float, as agreed)
    except ValueError:
        return f"weight is not a number: {weight_text!r}"
    try:
        # All parcel rules (id, names, weight range, service, duplicates) live in models.py
        hub.add(make_parcel(parcel_id, sender, destination, weight_kg, service))
    except ValueError as error:
        return str(error)
    return None
