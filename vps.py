"""Command-line tools for Vaigai Parcel Service bookings and routes."""

import argparse
import csv
import json
import sys
from pathlib import Path

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Copilot), checked against Task 3 requirements and sample output.
def load_bookings(path):
    """Load valid booking rows into a hub and collect rejected rows."""
    hub = Hub("Vaigai Parcel Service")
    rejected = []

    with open(path, "r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)
        next(reader, None)
        previous_line = reader.line_num

        for row in reader:
            line_number = previous_line + 1
            previous_line = reader.line_num
            if not row:
                continue

            values = [value.strip() for value in row]
            if len(values) != 5:
                rejected.append({
                    "line": line_number,
                    "reason": "Expected 5 values, got {}".format(len(values)),
                })
                continue

            parcel_id, sender, destination, weight_text, service = values
            try:
                weight_kg = float(weight_text)
            except ValueError:
                rejected.append({
                    "line": line_number,
                    "reason": "weight_kg must be a number",
                })
                continue

            try:
                parcel = make_parcel(
                    parcel_id, sender, destination, weight_kg, service
                )
                hub.add(parcel)
            except ValueError as error:
                rejected.append({"line": line_number, "reason": str(error)})

    return hub, rejected


def _load_roads(path):
    """Read road rows and build their undirected graph."""
    roads = []
    with open(path, "r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)
        next(reader, None)
        previous_line = reader.line_num

        for row in reader:
            line_number = previous_line + 1
            previous_line = reader.line_num
            if not row:
                continue

            values = [value.strip() for value in row]
            if len(values) != 3:
                raise ValueError(
                    "Invalid roads row at line {}: expected 3 values".format(
                        line_number
                    )
                )
            try:
                distance_km = int(values[2])
            except ValueError as error:
                raise ValueError(
                    "Invalid distance at roads line {}".format(line_number)
                ) from error
            roads.append((values[0], values[1], distance_km))

    return build_graph(roads)


def _build_parser():
    """Create the argument parser for the three VPS commands."""
    parser = argparse.ArgumentParser(prog="vps.py")
    commands = parser.add_subparsers(dest="command", required=True)

    summary_parser = commands.add_parser(
        "summary", help="summarize bookings in a CSV file"
    )
    summary_parser.add_argument("bookings", help="path to the bookings CSV")

    export_parser = commands.add_parser(
        "export", help="export booking results as JSON"
    )
    export_parser.add_argument("bookings", help="path to the bookings CSV")
    export_parser.add_argument("output", help="path for the output JSON")

    route_parser = commands.add_parser(
        "route", help="find the shortest route between two towns"
    )
    route_parser.add_argument("start", help="starting town")
    route_parser.add_argument("end", help="destination town")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv",
        help="roads CSV (default: data/roads.csv)",
    )

    return parser


def _print_summary(hub, rejected):
    """Print the four required booking summary lines."""
    service_counts = {service: 0 for service in ("express", "fragile", "standard")}
    for parcel in hub:
        service_counts[parcel.service] += 1

    services = ", ".join(
        "{}={}".format(service, service_counts[service])
        for service in sorted(service_counts)
    )
    print("Valid bookings: {}".format(len(hub)))
    print("Rejected rows: {}".format(len(rejected)))
    print("Total charge: Rs {}".format(hub.total_revenue()))
    print("By service: {}".format(services))


def main(argv=None):
    """Run a VPS command and return its process exit code."""
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return int(error.code)

    try:
        if args.command == "summary":
            hub, rejected = load_bookings(args.bookings)
            _print_summary(hub, rejected)
            return 0

        if args.command == "export":
            hub, rejected = load_bookings(args.bookings)
            report = {
                "valid_count": len(hub),
                "rejected": rejected,
                "total_charge": hub.total_revenue(),
                "parcels": [parcel.to_dict() for parcel in hub],
            }
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with output_path.open("w", encoding="utf-8") as json_file:
                json.dump(report, json_file, indent=2)
                json_file.write("\n")
            print("Wrote {} ({} parcels)".format(args.output, len(hub)))
            return 0

        graph = _load_roads(args.roads)
        distance_km, route = shortest_route(graph, args.start, args.end)
        if route:
            print("{} ({} km)".format(" -> ".join(route), distance_km))
        else:
            print("No route from {} to {}".format(args.start, args.end))
        return 0
    except FileNotFoundError as error:
        print(
            "Error: file not found: {}".format(error.filename),
            file=sys.stderr,
        )
        return 1
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
