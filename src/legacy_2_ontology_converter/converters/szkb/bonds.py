from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Sequence

from .instruments import load_instruments_complete, load_instrument_types
from ..utils import default_data_dir, ensure_output_dir, write_csv
from ...models import InstrumentComplete


def _read_instruments_complete_header(data_dir: Path | str | None = None) -> List[str]:
    """Read the original header of IN_INSTRUMENTS_COMPLETE.csv (semicolon separated).

    We mirror the header exactly to "copy all fields" into the bonds output.
    """
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    path = data_dir / "IN_INSTRUMENTS_COMPLETE.csv"
    # Scan for the first non-comment, non-empty line containing a delimiter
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
        # Fallback to first line
        header_line = lines[0] if lines else ""
    return [h.strip() for h in header_line.split(";")]


def _bond_type_ids(data_dir: Path | str | None = None) -> set[str]:
    """Build a set of instrument type IDs that represent bonds.

    Heuristic based on IT_TYPES names. Matches common bond-related terms.
    """
    types = load_instrument_types(data_dir)
    ids: set[str] = set()
    include_terms = (
        "oblig",  # Obligationen, Einzelobligationen, etc.
        "anleihe",  # Wandelanleihe, Optionsanleihen
        "note",  # Notes, Convertible Note, Floating Rate Note
        "zerobond",
        "pfandbrief",  # Pfandbriefe
        "treasury inflation",  # TIPS
    )
    exclude_terms = (
        "aktien",  # stocks
        "option",  # options, optionen (avoid option instruments unless explicitly bond-like)
        "future",
        "swap",
        "währung",
        "currency",
        "konto",
        "metall",
        "immobil",
        "krypto",
        "rohstoff",
        "agrar",
        "hedge",
        "fonds",
        "index",
        "certficate",  # CDs not bonds in this context
        "certificate",
        "bill",  # Treasury Bill (money market)
        "commercial paper",  # money market
        "geldmarkt",  # money market
        "spar",  # savings
        "schuldbrief",  # mortgage deed
        "grundschuld",
        "repo",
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
        if tid and any(term in low for term in include_terms) and not any(term in low for term in exclude_terms):
            ids.add(tid)
    return ids


def _is_bond_row(row: InstrumentComplete, bond_types: set[str]) -> bool:
    d = row.model_dump()  # type: ignore[assignment]
    t = d.get("instrumentType")
    if t is None:
        return False
    return str(t).strip() in bond_types


def convert_bonds(*, data_dir: Path | str | None = None) -> List[InstrumentComplete]:
    """Load instruments_complete and return only bond rows (unmapped, all fields kept)."""
    rows = load_instruments_complete(data_dir)
    bond_types = _bond_type_ids(data_dir)
    return [r for r in rows if _is_bond_row(r, bond_types)]


def write_bonds_csv(
    bonds: Sequence[InstrumentComplete],
    *,
    data_dir: Path | str | None = None,
    output_dir: Path | str | None = None,
    filename: str = "bonds.csv",
    encoding: str = "utf-8",
) -> Path:
    """Write bond rows to CSV, copying all original fields in original header order."""
    header = _read_instruments_complete_header(data_dir)

    def _rows() -> Iterable[Sequence[str]]:
        for item in bonds:
            d: Dict[str, object] = item.model_dump()  # type: ignore[assignment]
            yield [
                "" if d.get(col) is None else (str(d.get(col)) if not isinstance(d.get(col), str) else str(d.get(col)))
                for col in header
            ]

    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename
    write_csv(_rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_bonds(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    items = convert_bonds(data_dir=data_dir)
    return write_bonds_csv(items, data_dir=data_dir, output_dir=output_dir)
