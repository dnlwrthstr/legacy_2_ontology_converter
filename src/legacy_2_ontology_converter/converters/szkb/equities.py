from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Sequence

from .instruments import load_instruments_complete, load_instrument_types
from ..utils import default_data_dir, ensure_output_dir, write_csv
from ...models import InstrumentComplete


def _read_instruments_complete_header(data_dir: Path | str | None = None) -> List[str]:
    """Read the original header of IN_INSTRUMENTS_COMPLETE.csv (semicolon separated).

    We mirror the header exactly to "copy all fields" into the equities output.
    """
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


def _equity_type_ids(data_dir: Path | str | None = None) -> set[str]:
    """Build a set of instrument type IDs that represent equities (stocks).

    Heuristic based on IT_TYPES names. Matches common equity-related terms and excludes non-equity categories.
    """
    types = load_instrument_types(data_dir)
    ids: set[str] = set()
    include_terms = (
        "aktien",  # stocks
        "partizipationsschein",  # participation certificates
        "share",
        "stock",
        "equity",
    )
    exclude_terms = (
        # obvious non-equities
        "oblig",  # bonds
        "anleihe",
        "note",
        "zerobond",
        "pfandbrief",
        "treasury",
        "wandel",  # convertible
        "convertible",
        "option",  # options, optionsschein
        "future",
        "swap",
        "repo",
        "währung",
        "currency",
        "geldmarkt",  # money market
        "bill",
        "commercial paper",
        "spar",  # savings
        "konto",
        "fonds",  # funds
        "fund",
        "index",
        "certficate",
        "certificate",
        "krypto",
        "metall",
        "rohstoff",
        "immobil",
        "agrar",
        "hedge",
        "basket",
        "derivat",
        "derivative",
    )
    for t in types:
        d = t.model_dump()  # type: ignore[assignment]
        tid = str(d.get("id", "")).strip()
        name = ""
        if d.get("name@de") is not None:
            name = str(d["name@de"]).strip()
        elif d.get("name") is not None:
            name = str(d["name"]).strip()
        low = name.lower()
        if not tid:
            continue
        if any(term in low for term in include_terms) and not any(term in low for term in exclude_terms):
            ids.add(tid)
    return ids


def _is_equity_row(row: InstrumentComplete, equity_types: set[str]) -> bool:
    d = row.model_dump()  # type: ignore[assignment]
    t = d.get("instrumentType")
    if t is None:
        return False
    return str(t).strip() in equity_types


def convert_equities(*, data_dir: Path | str | None = None) -> List[InstrumentComplete]:
    """Load instruments_complete and return only equity rows (unmapped, all fields kept)."""
    rows = load_instruments_complete(data_dir)
    equity_types = _equity_type_ids(data_dir)
    return [r for r in rows if _is_equity_row(r, equity_types)]


def write_equities_csv(
    equities: Sequence[InstrumentComplete],
    *,
    data_dir: Path | str | None = None,
    output_dir: Path | str | None = None,
    filename: str = "equities.csv",
    encoding: str = "utf-8",
) -> Path:
    """Write equity rows to CSV, copying all original fields in original header order."""
    header = _read_instruments_complete_header(data_dir)

    def _rows() -> Iterable[Sequence[str]]:
        for item in equities:
            d: Dict[str, object] = item.model_dump()  # type: ignore[assignment]
            yield [
                "" if d.get(col) is None else (str(d.get(col)) if not isinstance(d.get(col), str) else str(d.get(col)))
                for col in header
            ]

    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename
    write_csv(_rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_equities(*, data_dir: Path | str | None = None, output_dir: Path | str | None = None) -> Path:
    items = convert_equities(data_dir=data_dir)
    return write_equities_csv(items, data_dir=data_dir, output_dir=output_dir)
