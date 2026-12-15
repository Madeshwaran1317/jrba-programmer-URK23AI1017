# Vaigai Parcel Service (VPS)

A Python-based parcel booking and delivery management system.

## Requirements

- Python 3.10 or later
- pytest

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Running the application

| Command | Description | Exit code |
|---|---|---|
| `python vps.py summary data/bookings.csv` | Displays valid bookings, rejected rows, total charges and service counts. | 0 on success, 1 on file error |
| `python vps.py export data/bookings.csv out/bookings.json` | Exports valid bookings and summary information to JSON. | 0 on success, 1 on file error |
| `python vps.py route Tiruchirappalli Madurai` | Finds the shortest route between two towns. | 0 on success or no route, 1 on error |

To specify a roads file:

```powershell
python vps.py route Tiruchirappalli Madurai --roads data/roads.csv
```

## Running tests

```powershell
python -m pytest -v
```

## Project files

- `algorithms.py` - Algorithms for duplicate detection, searching and shortest routes.
- `models.py` - Parcel classes and hub management.
- `vps.py` - Command-line application.
- `billing.py` - Billing and invoice calculations.
- `bench.py` - Algorithm benchmarking.
- `tests/` - Automated tests.
- `data/` - Input CSV files.
- `COMPLEXITY.md` - Algorithm complexity analysis.