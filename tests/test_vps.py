import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out

# ---- my own tests below ----


# AI-assisted (Claude), checked by me
@pytest.fixture
def road_graph():
    """Graph built from the official data/roads.csv."""
    import csv
    with open("data/roads.csv", newline="") as roads_file:
        reader = csv.reader(roads_file)
        next(reader)                                  # skip the header row
        return algorithms.build_graph([tuple(row) for row in reader])


# ---------- Task 1: algorithms.py ----------

@pytest.mark.parametrize("target, expected", [(3, 0), (21, 3), (55, 5), (4, -1), (100, -1), (1, -1)])
def test_binary_search_first_last_and_missing(target, expected):
    assert algorithms.binary_search([3, 8, 15, 21, 34, 55], target) == expected


def test_binary_search_empty_and_single_item():
    assert algorithms.binary_search([], 5) == -1
    assert algorithms.binary_search([7], 7) == 0
    assert algorithms.binary_search([7], 8) == -1


def test_merge_sort_returns_new_list_and_keeps_input():
    original = [42, 7, 19, 7, 3, 25]
    result = algorithms.merge_sort(original)
    assert result == [3, 7, 7, 19, 25, 42]
    assert original == [42, 7, 19, 7, 3, 25]
    assert result is not original


def test_merge_sort_is_stable_with_key():
    rows = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1002", "Thanjavur"),
            ("VPS1011", "Madurai"), ("VPS1005", "Kumbakonam")]
    result = algorithms.merge_sort(rows, key=lambda r: r[1])
    assert [r[0] for r in result] == ["VPS1003", "VPS1005", "VPS1001", "VPS1011", "VPS1002"]


def test_merge_sort_empty_and_one_item_give_new_lists():
    empty = []
    assert algorithms.merge_sort(empty) == [] and algorithms.merge_sort(empty) is not empty
    assert algorithms.merge_sort([5]) == [5]


def test_find_duplicates():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    assert algorithms.find_duplicates([]) == []
    assert algorithms.find_duplicates(["VPS1001", "VPS1002"]) == []


PARCELS = [("VPS1001", 2.5), ("VPS1002", 0.8), ("VPS1003", 12), ("VPS1005", 4.2),
           ("VPS1008", 6.75), ("VPS1011", 9.1), ("VPS1012", 18.4), ("VPS1014", 2),
           ("VPS1016", 5), ("VPS1013", 12)]


def test_top_k_heaviest_ties_use_smaller_id():
    assert algorithms.top_k_heaviest(PARCELS, 3) == ["VPS1012", "VPS1003", "VPS1013"]


@pytest.mark.parametrize("k", [0, -1])
def test_top_k_heaviest_k_zero_or_negative(k):
    assert algorithms.top_k_heaviest(PARCELS, k) == []


def test_top_k_heaviest_k_larger_than_list():
    result = algorithms.top_k_heaviest(PARCELS, 50)
    assert len(result) == len(PARCELS)
    assert result[0] == "VPS1012" and result[-1] == "VPS1002"


def test_build_graph_roads_go_both_ways():
    graph = algorithms.build_graph([("A", "B", 10), ("B", "C", 5)])
    assert graph == {"A": {"B": 10}, "B": {"A": 10, "C": 5}, "C": {"B": 5}}


@pytest.mark.parametrize("start, end, expected", [
    ("Tiruchirappalli", "Madurai", (165, ["Tiruchirappalli", "Dindigul", "Madurai"])),
    ("Tiruchirappalli", "Kumbakonam", (98, ["Tiruchirappalli", "Thanjavur", "Kumbakonam"])),
    ("Karur", "Kumbakonam", (178, ["Karur", "Tiruchirappalli", "Thanjavur", "Kumbakonam"])),
    ("Madurai", "Ariyalur", (260, ["Madurai", "Dindigul", "Tiruchirappalli", "Perambalur", "Ariyalur"])),
    ("Tiruchirappalli", "Rameswaram", (None, [])),
    ("Madurai", "Madurai", (0, ["Madurai"])),
])
def test_shortest_route_official_examples(road_graph, start, end, expected):
    assert algorithms.shortest_route(road_graph, start, end) == expected


@pytest.mark.parametrize("start, end, bad", [("Trichy", "Madurai", "Trichy"), ("Madurai", "Chennai", "Chennai")])
def test_shortest_route_unknown_town(road_graph, start, end, bad):
    with pytest.raises(ValueError, match=f"Unknown town: {bad}"):
        algorithms.shortest_route(road_graph, start, end)


# ---------- Task 2: models.py ----------

def make_three_parcel_hub():
    """Hub with the three Check-yourself parcels VPS1001, VPS1002 and VPS1003."""
    hub = models.Hub("Tiruchirappalli")
    hub.add(models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard"))
    hub.add(models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express"))
    hub.add(models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile"))
    return hub


@pytest.mark.parametrize("weight, service, expected", [
    (2.5, "standard", 100), (0.8, "Express", 90), (12, "fragile", 305),
    (0.4, "standard", 60), (30, "standard", 640), (1, " EXPRESS ", 90),
])
def test_charges_for_each_service(weight, service, expected):
    assert models.make_parcel("VPS1001", "A", "B", weight, service).charge() == expected


def test_fragile_is_a_standard_parcel():
    parcel = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    assert type(parcel) is models.FragileParcel
    assert isinstance(parcel, models.StandardParcel)
    assert parcel.service == "fragile"


def test_make_parcel_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 1, "overnight")


@pytest.mark.parametrize("parcel_id, sender, destination, weight", [
    ("VPS12", "A", "B", 1), ("VPS10011", "A", "B", 1), ("vps1001", "A", "B", 1),
    ("VPS1001", "   ", "B", 1), ("VPS1001", "A", "", 1),
    ("VPS1001", "A", "B", 0), ("VPS1001", "A", "B", 30.5), ("VPS1001", "A", "B", -2),
    ("VPS1001", "A", "B", True), ("VPS1001", "A", "B", "5"), ("VPS1001", "A", "B", None),
])
def test_parcel_rejects_bad_input(parcel_id, sender, destination, weight):
    with pytest.raises(ValueError):
        models.StandardParcel(parcel_id, sender, destination, weight)


def test_new_parcel_state_and_trimmed_text():
    parcel = models.StandardParcel("VPS1001", "  Sri Ganesh Stores ", " Madurai ", 2.5)
    assert parcel.status == "BOOKED" and parcel.history == ["BOOKED"]
    assert parcel.sender == "Sri Ganesh Stores" and parcel.destination == "Madurai"
    assert repr(parcel) == "StandardParcel('VPS1001', 'Madurai', 2.5 kg, BOOKED)"


def test_advance_to_delivered_then_error():
    parcel = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    for _ in range(3):
        parcel.advance()
    assert parcel.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        parcel.advance()


def test_mark_returned_rules():
    parcel = models.make_parcel("VPS1001", "A", "B", 1, "standard")
    with pytest.raises(models.InvalidStatusError):
        parcel.mark_returned()                       # not allowed while BOOKED
    parcel.advance()
    parcel.advance()
    parcel.mark_returned()                           # allowed from OUT_FOR_DELIVERY
    assert parcel.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "RETURNED"]
    with pytest.raises(models.InvalidStatusError):
        parcel.advance()
    with pytest.raises(models.InvalidStatusError):
        parcel.mark_returned()


def test_to_dict_keys_and_values():
    data = models.make_parcel("VPS1003", " Arul Pharma ", "Karur", 12.0, "fragile").to_dict()
    assert data == {"parcel_id": "VPS1003", "sender": "Arul Pharma", "destination": "Karur",
                    "service": "fragile", "weight_kg": 12.0, "charge": 305}


def test_hub_len_revenue_find_and_duplicate():
    hub = make_three_parcel_hub()
    assert len(hub) == 3 and hub.total_revenue() == 495
    assert hub.find("VPS9999") is None
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "X", "Y", 1, "standard"))
    assert len(hub) == 3                             # the duplicate was not added


def test_hub_returned_parcel_not_counted():
    hub = make_three_parcel_hub()
    hub.find("VPS1002").advance()
    hub.find("VPS1002").mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}


def test_hub_iteration_and_parcels_for_keep_order():
    hub = make_three_parcel_hub()
    hub.add(models.make_parcel("VPS1011", "Meenakshi Sweets", "Madurai", 9.1, "express"))
    assert [p.parcel_id for p in hub] == ["VPS1001", "VPS1002", "VPS1003", "VPS1011"]
    assert [p.parcel_id for p in hub.parcels_for("Madurai")] == ["VPS1001", "VPS1011"]
    assert hub.parcels_for("Chennai") == []
    assert models.Hub("Empty").count_by_status() == {} and models.Hub("Empty").total_revenue() == 0


# ---------- Task 3: vps.py ----------

def test_load_bookings_official_file():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]
    reasons = [row["reason"] for row in rejected]
    assert reasons[0] == "weight is not a number: ''"
    assert reasons[1] == "Duplicate parcel id: VPS1002"
    assert "35" in reasons[2]
    assert reasons[3] == "Unknown service: overnight"
    assert "VP1010" in reasons[4]
    assert "-2" in reasons[5]
    assert reasons[6] == "expected 5 values, got 3"


def test_load_bookings_strips_spaces():
    hub, _ = vps.load_bookings("data/bookings.csv")
    assert hub.find("VPS1003").sender == "Arul Pharma"
    assert hub.find("VPS1011").weight_kg == 9.1
    assert hub.find("VPS1006").service == "express"


# AI-assisted (Claude), checked by me
def test_load_bookings_counts_blank_lines(tmp_path):
    bookings = tmp_path / "b.csv"
    bookings.write_text("parcel_id,sender,destination,weight_kg,service\n"
                        "\n\n"
                        "VPS1001,A,B,abc,standard\n"
                        "   \n"
                        "VPS1002,A,B,1,standard,extra\n", encoding="utf-8")
    hub, rejected = vps.load_bookings(bookings)
    assert len(hub) == 0
    assert rejected == [{"line": 4, "reason": "weight is not a number: 'abc'"},
                        {"line": 6, "reason": "expected 5 values, got 6"}]


def test_summary_prints_exactly_four_lines(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert capsys.readouterr().out == ("Valid bookings: 11\n"
                                       "Rejected rows: 7\n"
                                       "Total charge: Rs 2085\n"
                                       "By service: express=4, fragile=3, standard=4\n")


def test_summary_shows_services_with_zero(tmp_path, capsys):
    bookings = tmp_path / "one.csv"
    bookings.write_text("parcel_id,sender,destination,weight_kg,service\n"
                        "VPS1001,A,Madurai,2.5,standard\n", encoding="utf-8")
    assert vps.main(["summary", str(bookings)]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "By service: express=0, fragile=0, standard=1"


# AI-assisted (Claude), checked by me
def test_export_writes_json_and_creates_folder(tmp_path, capsys):
    import json
    output = tmp_path / "new_folder" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(output)]) == 0
    assert capsys.readouterr().out == f"Wrote {output} (11 parcels)\n"
    report = json.loads(output.read_text(encoding="utf-8"))
    assert list(report) == ["valid_count", "rejected", "total_charge", "parcels"]
    assert report["valid_count"] == 11 and report["total_charge"] == 2085
    assert len(report["rejected"]) == 7
    assert report["parcels"][0] == {"parcel_id": "VPS1001", "sender": "Sri Ganesh Stores",
                                    "destination": "Madurai", "service": "standard",
                                    "weight_kg": 2.5, "charge": 100}
    assert report["parcels"][2]["sender"] == "Arul Pharma"


@pytest.mark.parametrize("start, end, expected", [
    ("Tiruchirappalli", "Madurai", "Tiruchirappalli -> Dindigul -> Madurai (165 km)\n"),
    ("Tiruchirappalli", "Rameswaram", "No route from Tiruchirappalli to Rameswaram\n"),
])
def test_route_command_output(capsys, start, end, expected):
    assert vps.main(["route", start, end]) == 0
    assert capsys.readouterr().out == expected


def test_route_unknown_town_goes_to_stderr(capsys):
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    captured = capsys.readouterr()
    assert captured.err == "Error: Unknown town: Trichy\n"
    assert captured.out == ""


@pytest.mark.parametrize("argv", [["summary", "missing.csv"],
                                  ["export", "missing.csv", "out/x.json"],
                                  ["route", "Karur", "Madurai", "--roads", "missing.csv"]])
def test_missing_file_error(capsys, argv):
    assert vps.main(argv) == 1
    assert capsys.readouterr().err == "Error: file not found: missing.csv\n"


def test_bad_arguments_return_exit_code_not_traceback(capsys):
    assert vps.main([]) == 2
    assert vps.main(["summary"]) == 2
    assert "usage:" in capsys.readouterr().err


# ---------- Task 4: billing.py (one test per bug, written before each fix) ----------

@pytest.mark.parametrize("weight, expected", [(2.3, 3), (0.2, 1), (4, 4), (0.01, 1), (29.0001, 30)])
def test_round_up_kg_always_rounds_up_minimum_1(weight, expected):
    assert billing.round_up_kg(weight) == expected


@pytest.mark.parametrize("actual, l, w, h, expected", [
    (2, 40, 30, 20, 5),        # volumetric 4.8 kg is higher -> 5
    (7.2, 10, 10, 10, 8),      # actual 7.2 kg is higher -> 8
    (3, 50, 10, 10, 3),        # volumetric exactly 1.0 kg, actual 3 kg is higher -> 3
])
def test_chargeable_weight_uses_higher_weight(actual, l, w, h, expected):
    assert billing.chargeable_weight(actual, l, w, h) == expected


@pytest.mark.parametrize("text, expected", [("Rs 1,250", 1250), (" 980 ", 980), ("Rs 1,25,000", 125000)])
def test_parse_amount_handles_commas_and_spaces(text, expected):
    assert billing.parse_amount(text) == expected


@pytest.mark.parametrize("amount, expected", [(4999, 0), (5000, 5), (19999, 5), (20000, 10), (0, 0), (50000, 10)])
def test_discount_percent_includes_slab_amount(amount, expected):
    assert billing.discount_percent(amount) == expected


def test_add_line_starts_new_list_each_time():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]
    assert first == [{"description": "Parcel VPS1001", "amount": 100}]   # first is not changed later
    existing = [{"description": "Old", "amount": 1}]
    assert billing.add_line("New", 2, existing) is existing and len(existing) == 2


@pytest.mark.parametrize("amounts, expected", [
    ([3000, 2500], {"subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}),
    ([4000], {"subtotal": 4000, "discount": 0, "gst": 720, "total": 4720}),
    ([], {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}),
    ([15000, 5000], {"subtotal": 20000, "discount": 2000, "gst": 3240, "total": 21240}),
])
def test_invoice_total_counts_every_line(amounts, expected):
    lines = [{"amount": amount} for amount in amounts]
    assert billing.invoice_total(lines) == expected
