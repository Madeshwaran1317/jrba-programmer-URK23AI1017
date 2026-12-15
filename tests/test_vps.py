import pytest

import algorithms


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
