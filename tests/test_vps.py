import json

import pytest

import algorithms
import models
import vps
import billing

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


# AI-assisted (Copilot), checked against the Task 3 PDF data and expected outputs.
def test_load_bookings_sample_counts_and_rejected_line_numbers():
    hub, rejected = vps.load_bookings("data/bookings.csv")

    assert len(hub) == 11
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"


def test_load_bookings_preserves_physical_lines_and_trims_values(tmp_path):
    bookings_file = tmp_path / "bookings.csv"
    bookings_file.write_text(
        "parcel_id,sender,destination,weight_kg,service\n"
        "VPS1001,  Sender  , Town ,1, STANDARD\n"
        "\n"
        "VPS1002,Other,Town,,standard\n"
        "VPS1003,Other,Town,1,unknown\n"
        "VPS1001,Other,Town,1,express\n"
        "VPS1004,Other,Town\n",
        encoding="utf-8",
    )

    hub, rejected = vps.load_bookings(bookings_file)

    assert len(hub) == 1
    assert hub.find("VPS1001").sender == "Sender"
    assert [row["line"] for row in rejected] == [4, 5, 6, 7]
    assert "weight_kg" in rejected[0]["reason"]
    assert rejected[1]["reason"] == "Unknown service: unknown"
    assert rejected[2]["reason"] == "Duplicate parcel id: VPS1001"


def test_summary_command_prints_exact_four_lines(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert capsys.readouterr().out == (
        "Valid bookings: 11\n"
        "Rejected rows: 7\n"
        "Total charge: Rs 2085\n"
        "By service: express=4, fragile=3, standard=4\n"
    )


def test_export_command_creates_directory_and_expected_json(tmp_path, capsys):
    output_file = tmp_path / "reports" / "report.json"

    assert vps.main([
        "export", "data/bookings.csv", str(output_file)
    ]) == 0
    assert capsys.readouterr().out == "Wrote {} (11 parcels)\n".format(output_file)

    report = json.loads(output_file.read_text(encoding="utf-8"))
    assert list(report) == ["valid_count", "rejected", "total_charge", "parcels"]
    assert report["valid_count"] == 11
    assert [row["line"] for row in report["rejected"]] == [5, 9, 10, 12, 13, 18, 20]
    assert report["total_charge"] == 2085
    assert report["parcels"][0] == {
        "parcel_id": "VPS1001",
        "sender": "Sri Ganesh Stores",
        "destination": "Madurai",
        "service": "standard",
        "weight_kg": 2.5,
        "charge": 100,
    }


def test_route_command_found_and_no_route(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert capsys.readouterr().out == (
        "Tiruchirappalli -> Dindigul -> Madurai (165 km)\n"
    )

    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert capsys.readouterr().out == (
        "No route from Tiruchirappalli to Rameswaram\n"
    )


def test_route_command_accepts_custom_roads_file(tmp_path, capsys):
    roads_file = tmp_path / "roads.csv"
    roads_file.write_text(
        "from,to,km\nTown A,Town B,7\n",
        encoding="utf-8",
    )

    assert vps.main([
        "route", "Town A", "Town B", "--roads", str(roads_file)
    ]) == 0
    assert capsys.readouterr().out == "Town A -> Town B (7 km)\n"


def test_missing_file_and_unknown_town_errors_go_to_stderr(capsys):
    assert vps.main(["summary", "missing.csv"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "Error: file not found: missing.csv\n"

    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "Error: Unknown town: Trichy\n"


def test_main_returns_argparse_error_code_without_raising(capsys):
    assert vps.main(["unknown-command"]) == 2
    assert "usage:" in capsys.readouterr().err

# AI-assisted (ChatGPT), checked by me.
def test_round_up_kg_edge_cases():
    assert billing.round_up_kg(2.3) == 3
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4.0) == 4

# AI-assisted (ChatGPT), checked by me.
def test_chargeable_weight_uses_higher_weight():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8

# AI-assisted (ChatGPT), checked by me.
def test_parse_amount_handles_currency_and_commas():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980

# AI-assisted (ChatGPT), checked by me.
def test_discount_percent_includes_threshold_amounts():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10

# AI-assisted (ChatGPT), checked by me.
def test_add_line_creates_fresh_list_by_default():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)

    assert first == [
        {"description": "Parcel VPS1001", "amount": 100}
    ]
    assert second == [
        {"description": "Parcel VPS1002", "amount": 90}
    ]

# AI-assisted (ChatGPT), checked by me.
def test_invoice_total_includes_every_line():
    assert billing.invoice_total([
        {"amount": 3000},
        {"amount": 2500}
    ]) == {
        "subtotal": 5500,
        "discount": 275,
        "gst": 940,
        "total": 6165
    }

    assert billing.invoice_total([
        {"amount": 4000}
    ]) == {
        "subtotal": 4000,
        "discount": 0,
        "gst": 720,
        "total": 4720
    }

    assert billing.invoice_total([]) == {
        "subtotal": 0,
        "discount": 0,
        "gst": 0,
        "total": 0
    }