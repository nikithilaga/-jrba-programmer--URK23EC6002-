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
