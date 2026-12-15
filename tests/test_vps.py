import pytest

import algorithms
import models


# AI-assisted (Copilot); verify the cases against the PDF before submission.
def test_binary_search_finds_and_misses_items():
    items = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(items, 21) == 3
    assert algorithms.binary_search(items, 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_returns_sorted_copy():
    items = [42, 7, 19, 7, 3, 25]
    result = algorithms.merge_sort(items)
    assert result == [3, 7, 7, 19, 25, 42]
    assert items == [42, 7, 19, 7, 3, 25]
    assert result is not items


def test_merge_sort_is_stable_with_key():
    rows = [("VPS1003", "Madurai"), ("VPS1001", "Madurai"), ("VPS1002", "Karur")]
    assert algorithms.merge_sort(rows, key=lambda row: row[1]) == [
        ("VPS1002", "Karur"),
        ("VPS1003", "Madurai"),
        ("VPS1001", "Madurai"),
    ]


def test_find_duplicates_once_in_alphabetical_order():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    assert algorithms.find_duplicates([]) == []


def test_top_k_heaviest_orders_ties_by_id_and_handles_limits():
    parcels = [("VPS1001", 2.5), ("VPS1003", 12), ("VPS1013", 12)]
    assert algorithms.top_k_heaviest(parcels, 2) == ["VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert algorithms.top_k_heaviest(parcels, -1) == []
    assert algorithms.top_k_heaviest(parcels, 8) == ["VPS1003", "VPS1013", "VPS1001"]


def test_build_graph_adds_roads_in_both_directions():
    graph = algorithms.build_graph([("Trichy", "Karur", 80)])
    assert graph == {"Trichy": {"Karur": 80}, "Karur": {"Trichy": 80}}


def test_shortest_route_finds_best_path_and_same_town():
    graph = algorithms.build_graph([
        ("Trichy", "Karur", 80),
        ("Trichy", "Dindigul", 100),
        ("Dindigul", "Madurai", 65),
        ("Karur", "Madurai", 200),
    ])
    assert algorithms.shortest_route(graph, "Trichy", "Madurai") == (
        165, ["Trichy", "Dindigul", "Madurai"]
    )
    assert algorithms.shortest_route(graph, "Trichy", "Trichy") == (0, ["Trichy"])


def test_shortest_route_returns_no_route_for_disconnected_towns():
    graph = algorithms.build_graph([("Ramanathapuram", "Rameswaram", 55),
                                    ("Trichy", "Karur", 80)])
    assert algorithms.shortest_route(graph, "Trichy", "Rameswaram") == (None, [])


def test_shortest_route_rejects_unknown_towns():
    graph = algorithms.build_graph([("Trichy", "Karur", 80)])
    with pytest.raises(ValueError, match="Unknown town: Unknown"):
        algorithms.shortest_route(graph, "Unknown", "Karur")


def test_make_parcel_pricing_and_fragile_inheritance():
    standard = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    express = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, " EXPRESS ")
    fragile = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")

    assert standard.charge() == 100
    assert express.charge() == 90
    assert fragile.charge() == 305
    assert isinstance(fragile, models.StandardParcel)
    assert fragile.service == "fragile"


@pytest.mark.parametrize(
    "parcel_id,sender,destination,weight",
    [
        ("VPS12", "A", "B", 1),
        ("VPS１２３４", "A", "B", 1),
        ("VPS1001", "  ", "B", 1),
        ("VPS1001", "A", "\t", 1),
        ("VPS1001", "A", "B", "5"),
        ("VPS1001", "A", "B", True),
        ("VPS1001", "A", "B", 0),
        ("VPS1001", "A", "B", 30.1),
        ("VPS1001", "A", "B", float("nan")),
    ],
)
def test_parcel_rejects_invalid_constructor_values(parcel_id, sender, destination, weight):
    with pytest.raises(ValueError):
        models.StandardParcel(parcel_id, sender, destination, weight)


def test_billable_weight_boundaries_and_maximum_standard_charge():
    assert models.StandardParcel("VPS1001", "A", "B", 0.4).billable_kg() == 1
    assert models.StandardParcel("VPS1002", "A", "B", 12).billable_kg() == 12
    assert models.StandardParcel("VPS1003", "A", "B", 30).charge() == 640


def test_status_history_and_invalid_transitions():
    parcel = models.StandardParcel("VPS1001", "A", "B", 1)
    parcel.advance()
    parcel.advance()
    parcel.advance()
    assert parcel.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        parcel.advance()

    returned = models.StandardParcel("VPS1002", "A", "B", 1)
    with pytest.raises(models.InvalidStatusError):
        returned.mark_returned()
    returned.advance()
    returned.mark_returned()
    assert returned.history == ["BOOKED", "IN_TRANSIT", "RETURNED"]
    with pytest.raises(models.InvalidStatusError):
        returned.advance()


def test_make_parcel_rejects_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 1, "overnight")


def test_hub_operations_preserve_order_and_exclude_returned_revenue():
    hub = models.Hub("VPS Trichy")
    first = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    second = models.make_parcel("VPS1002", "B", "Madurai", 0.8, "express")
    third = models.make_parcel("VPS1003", "C", "Karur", 12, "fragile")
    for parcel in (first, second, third):
        hub.add(parcel)

    assert len(hub) == 3
    assert list(hub) == [first, second, third]
    assert hub.find("VPS1002") is second
    assert hub.find("VPS9999") is None
    assert hub.parcels_for("Madurai") == [first, second]
    assert hub.count_by_status() == {"BOOKED": 3}
    assert hub.total_revenue() == 495

    second.advance()
    second.mark_returned()
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}
    assert hub.total_revenue() == 405

    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.StandardParcel("VPS1002", "D", "Karur", 1))


def test_parcel_dictionary_and_representation():
    parcel = models.StandardParcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5)
    assert parcel.to_dict() == {
        "parcel_id": "VPS1001",
        "sender": "Sri Ganesh Stores",
        "destination": "Madurai",
        "service": "standard",
        "weight_kg": 2.5,
        "charge": 100,
    }
    assert repr(parcel) == "StandardParcel('VPS1001', 'Madurai', 2.5 kg, BOOKED)"
