# legacy-2-ontology-converter

Utilities to load legacy SZKB CSV datasets and convert them to typed models/ontology.

## Overview

This project provides a small toolkit to parse several legacy SZKB CSV exports into
typed Python models (via Pydantic) and exposes simple helpers to load all datasets at
once. A tiny demo entrypoint prints how many records were loaded per dataset.

Key bits:
- Python 3.11+
- Pydantic v2 models under `src/legacy_2_ontology_converter/models`
- CSV loaders and conversion helpers under `src/legacy_2_ontology_converter/converters`
- Optional data directory configured with the `SZKB_DIR` environment variable

## Project structure

```
.
├── data/
│   └── szkb/
│       ├── CC_CROSS_RATES .csv
│       ├── IN_INSTRUMENTS_COMPLETE.csv
│       ├── IN_INSTRUMENTS_UPDATE.csv
│       ├── IN_ULTIMATE_ISSUERS.csv
│       ├── IT_TYPES.csv
│       ├── LS_LISTINGS_COMPLETE.csv
│       ├── QT_QUOTES .csv
│       └── TP_TRADINGPLACES.csv
├── src/
│   ├── legacy_2_ontology_converter/
│   │   ├── converters/
│   │   │   └── szkb_converter.py
│   │   └── models/
│   │       ├── ...
│   │       └── szkb/
│   │           ├── cross_rate.py
│   │           ├── instrument.py
│   │           ├── instrument_complete.py
│   │           ├── instrument_type.py
│   │           ├── instrument_update.py
│   │           ├── listing_complete.py
│   │           ├── quote.py
│   │           └── trading_place.py
│   └── main.py
└── pyproject.toml
```

## Installation

This project uses a standard `src/` layout and Hatchling build backend. You can install it
directly from the source tree in editable mode during development:

```
python -m venv .venv
source ./.venv/bin/activate  # Windows: .\.venv\Scripts\activate
pip install -U pip
pip install -e .
```

Requirements are minimal and declared in `pyproject.toml`:
- `pydantic>=2.7`

## Supplying data

By default the loader looks for CSV files under `./data/szkb`. You can override the root
directory via the `SZKB_DIR` environment variable to point to another folder containing the
same CSV file names.

Examples:

```
# Use default relative path
tree data/szkb

# Or set an absolute directory
export SZKB_DIR=/path/to/my/szkb
```

Expected files include:
- `CC_CROSS_RATES .csv` (note the space in the file name in the legacy export)
- `IN_INSTRUMENTS_COMPLETE.csv`
- `IN_INSTRUMENTS_UPDATE.csv`
- `IN_ULTIMATE_ISSUERS.csv`
- `IT_TYPES.csv`
- `LS_LISTINGS_COMPLETE.csv`
- `QT_QUOTES .csv` (legacy space)
- `TP_TRADINGPLACES.csv`

## Usage

There are two primary ways to run the loader: via the console script or programmatically.

### Console script

A CLI entrypoint is defined as `legacy2onto` with a `counts` command:

```
# Using default ./data/szkb
legacy2onto counts

# Or point to a custom directory
legacy2onto counts --data-dir /path/to/szkb

# Alternatively via environment
SZKB_DIR=/path/to/szkb legacy2onto counts
```

This command loads all SZKB datasets it can find and prints the number of parsed records per
dataset.

### As a Python module

```
from pathlib import Path
from legacy_2_ontology_converter.converters import load_all_szkb

# Optionally choose a custom directory; pass None to use default ./data/szkb
datasets = load_all_szkb(Path("/path/to/szkb"))

for name, items in datasets.items():
    print(name, len(items))
```

You can also run the small demo script directly:

```
python -m legacy_2_ontology_converter.main
# or, with explicit environment override
SZKB_DIR=/path/to/szkb python -m legacy_2_ontology_converter.main
```

## Development

Optional development dependencies are defined in the `dev` extras. To set up a development
environment with formatting, linting, type checks, and tests:

```
pip install -e .[dev]

# Format & lint
ruff check src && ruff format src
black src

# Type checks
mypy

# Run tests (if/when tests are added under tests/)
pytest -q
```

Configuration for Black, Ruff, Mypy, and Pytest lives in `pyproject.toml`.

## License

Specify your license here. If unsure, consider MIT or Apache-2.0 and update this section
accordingly.
