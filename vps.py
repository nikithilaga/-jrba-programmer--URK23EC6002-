"""Task 3 - command-line tool for Vaigai Parcel Service."""
import argparse
import csv
import json
import sys
from pathlib import Path

from models import SERVICE_CLASSES, Hub, make_parcel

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


# AI-assisted (Claude), checked by me
def count_by_service(hub):
    """Return {service: count} for every known service (zero included), sorted A-Z."""
    counts = {service: 0 for service in sorted(SERVICE_CLASSES)}
    for parcel in hub:
        counts[parcel.service] += 1
    return counts


def run_summary(args):
    """Print the 4-line summary of a bookings file and return exit code 0."""
    hub, rejected = load_bookings(args.bookings)
    by_service = ", ".join(f"{service}={count}" for service, count in count_by_service(hub).items())
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {by_service}")
    return 0


# AI-assisted (Claude), checked by me
def run_export(args):
    """Write the bookings report as JSON (creating the folder) and return exit code 0."""
    hub, rejected = load_bookings(args.bookings)
    report = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],     # file order
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)  # e.g. creates out/ if missing
    with open(output_path, "w", encoding="utf-8") as output_file:
        json.dump(report, output_file, indent=2)
    print(f"Wrote {args.output} ({len(hub)} parcels)")
    return 0


# AI-assisted (Claude), checked by me
def build_parser():
    """Return the argparse parser with the summary, export and route commands."""
    parser = argparse.ArgumentParser(prog="vps.py", description="Vaigai Parcel Service tool")
    commands = parser.add_subparsers(dest="command", required=True)

    summary = commands.add_parser("summary", help="check a bookings CSV and print totals")
    summary.add_argument("bookings", help="path to the bookings CSV file")
    summary.set_defaults(handler=run_summary)

    export = commands.add_parser("export", help="write a JSON report of a bookings CSV")
    export.add_argument("bookings", help="path to the bookings CSV file")
    export.add_argument("output", help="path of the JSON file to write")
    export.set_defaults(handler=run_export)
    return parser


# AI-assisted (Claude), checked by me
def main(argv=None):
    """Run the command in argv (or sys.argv) and return the exit code."""
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exit_request:               # bad arguments or --help: argparse has printed
        return exit_request.code                     # its message; return the code, never exit here
    try:
        return args.handler(args)
    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}", file=sys.stderr)
    except ValueError as error:                      # e.g. "Unknown town: Trichy" from shortest_route
        print(f"Error: {error}", file=sys.stderr)
    except OSError as error:                         # e.g. a folder given instead of a file
        print(f"Error: cannot use {error.filename}: {error.strerror}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
