# Vaigai Parcel Service (VPS) – Parcel Tool

A small Python tool for Vaigai Parcel Service, a courier company with its hub in Tiruchirappalli.
It checks each day's bookings CSV, works out the charge for every parcel, finds the shortest
van route between towns, and calculates monthly business bills.

Built for JRBA Section 2 – Software Programmer. Uses only the Python standard library and pytest.

## Project files

| File | Purpose |
|---|---|
| `algorithms.py` | Binary search, stable merge sort, duplicates, top-k, road graph and Dijkstra route |
| `models.py` | `Parcel`, `StandardParcel`, `ExpressParcel`, `FragileParcel`, `Hub`, `make_parcel`, `InvalidStatusError` |
| `vps.py` | Command-line tool (`summary`, `export`, `route`) |
| `billing.py` | Monthly billing module (debugged in Task 4) |
| `bench.py` | Timing experiment: `x in list` vs `binary_search` vs `x in set` |
| `data/` | `roads.csv` and `bookings.csv` |
| `tests/test_vps.py` | pytest test suite |

## How to run

Requires Python 3.10 or newer. Run every command from the top folder of the repository.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac/Linux
pip install -r requirements.txt

python vps.py summary data/bookings.csv
python vps.py export data/bookings.csv out/report.json
python vps.py route Tiruchirappalli Madurai
python bench.py
python -m pytest -v
```

## Commands of vps.py

| Command | What it does | Exit codes |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Loads the bookings, rejects bad rows and prints 4 lines: valid bookings, rejected rows, total charge (Rs) and the count per service (`express`, `fragile`, `standard`, A–Z) | `0` success; `1` file not found or unreadable; `2` wrong arguments |
| `python vps.py export <bookings.csv> <output.json>` | Writes a JSON report with `valid_count`, `rejected`, `total_charge` and `parcels`, creating the output folder if needed, and prints `Wrote <output.json> (<n> parcels)` | `0` success; `1` file not found or unreadable; `2` wrong arguments |
| `python vps.py route <from> <to> [--roads <file>]` | Prints the shortest route, e.g. `Tiruchirappalli -> Dindigul -> Madurai (165 km)`, or `No route from <from> to <to>`. Uses `data/roads.csv` unless `--roads` is given | `0` route found or no route; `1` unknown town or file not found; `2` wrong arguments |

Errors are printed to stderr as `Error: ...` and never show a Python traceback.
