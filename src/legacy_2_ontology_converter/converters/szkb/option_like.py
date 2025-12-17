from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set

from .instruments import load_instruments_complete, load_instrument_types
from ..utils import default_data_dir, ensure_output_dir, write_csv
from ...models import InstrumentComplete


def _read_instruments_complete_header(data_dir: Path | str | None = None) -> List[str]:
    """Read the original header of IN_INSTRUMENTS_COMPLETE.csv (semicolon separated)."""
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    path = data_dir / "IN_INSTRUMENTS_COMPLETE.csv"
    lines = path.read_text(encoding="utf-8").splitlines()
    header_line = None
    for line in lines:
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if ";" in s:
            header_line = s
            break
    if header_line is None:
        header_line = lines[0] if lines else ""
    return [h.strip() for h in header_line.split(";")]


def _option_like_type_ids(data_dir: Path | str | None = None) -> Set[str]:
    """Derive a set of instrument type IDs that are option-like based on IT_TYPES names.

    This is intentionally broader than plain options and may include structured/derivative buckets
    that often embed optionality. The selection is data-driven via type-name patterns with a
    curated allow/exclude list so it can be refined later.
    """
    types = load_instrument_types(data_dir)
    ids: Set[str] = set()

    # Always include the strict option ids if present
    ALWAYS_INCLUDE = {"2201", "3501", "3502", "3503"}

    # Include if name matches any of these substrings (case-insensitive). German names in source.
    include_terms = (
        "option",         # Options, OTC-Options, Optionsanleihen, Optionsschein
        "optionsschein",  # warrants
        "swaption",       # swaptions
        "derivat",        # derivative buckets
        "strukt",         # strukturierte produkte
    )

    # Exclude terms to avoid sweeping in pure bonds/equities/money-market/etc.
    exclude_terms = (
        "aktien",    # equities
        "oblig",     # bonds
        "anleihe",   # bonds
        "pfandbrief",
        "spar",      # savings
        "geldmarkt", # money market
        "konto",     # accounts
        "währung",   # currency
        "currency",
        "immobil",   # real estate
        "metall",    # metals
        "rohstoff",  # commodities
        "agrar",     # agriculture
        "fonds",     # funds
        "index",     # indices
    )

    # Curated allow-list for known structured/derivative families that are often option-like
    ALLOW_IDS = {
        # "Übrige Derivate ..." families (if present in IT_TYPES)
        "9719", "9729", "9739", "9749", "9759", "9769", "9779",
        # "Übrige Strukturierte Produkte mit Aktiencharakter" often contain embedded options
        "9339",
        # Hybrid/structured product families (optional, may include optionality)
        "601", "602", "603", "604", "605", "606", "607",
    }

    for t in types:
        d = t.model_dump()  # type: ignore[assignment]
        tid = str(d.get("id", "")).strip()
        name = ""
        if d.get("name@de") is not None:
            name = str(d["name@de"]).strip()
        elif d.get("name") is not None:
            name = str(d["name"]).strip()

        if not tid:
            continue

        low = name.lower()
        if tid in ALWAYS_INCLUDE or tid in ALLOW_IDS:
            ids.add(tid)
            continue

        if any(term in low for term in include_terms) and not any(term in low for term in exclude_terms):
            ids.add(tid)

    return ids


def _is_option_like_row(row: InstrumentComplete, allowed: Set[str]) -> bool:
    d = row.model_dump()  # type: ignore[assignment]
    t = d.get("instrumentType")
    if t is None:
        return False
    return str(t).strip() in allowed


def convert_option_like(*, data_dir: Path | str | None = None) -> List[InstrumentComplete]:
    """Return instruments whose types are considered option-like (broader than plain options)."""
    rows = load_instruments_complete(data_dir)
    allowed = _option_like_type_ids(data_dir)
    return [r for r in rows if _is_option_like_row(r, allowed)]


def write_option_like_csv(
    items: Sequence[InstrumentComplete],
    *,
    data_dir: Path | str | None = None,
    output_dir: Path | str | None = None,
    filename: str = "option_like.csv",
    encoding: str = "utf-8",
) -> Path:
    """Write option-like rows to CSV, copying original fields in original order."""
    header = _read_instruments_complete_header(data_dir)

    def _rows() -> Iterable[Sequence[str]]:
        for item in items:
            d: Dict[str, object] = item.model_dump()  # type: ignore[assignment]
            yield [
                "" if d.get(col) is None else (str(d.get(col)) if not isinstance(d.get(col), str) else str(d.get(col)))
                for col in header
            ]

    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename
    write_csv(_rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_option_like(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    items = convert_option_like(data_dir=data_dir)
    return write_option_like_csv(items, data_dir=data_dir, output_dir=output_dir)
