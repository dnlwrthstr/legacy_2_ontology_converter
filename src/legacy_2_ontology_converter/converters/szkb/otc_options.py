from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Sequence

from .instruments import load_instruments_complete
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


def _is_otc_options_row(row: InstrumentComplete) -> bool:
    """Identify OTC options by IT_TYPES id 3502."""
    d = row.model_dump()  # type: ignore[assignment]
    t = d.get("instrumentType")
    if t is None:
        return False
    return str(t).strip() in {"3502"}


def convert_otc_options(*, data_dir: Path | str | None = None) -> List[InstrumentComplete]:
    rows = load_instruments_complete(data_dir)
    return [r for r in rows if _is_otc_options_row(r)]


def write_otc_options_csv(
    items: Sequence[InstrumentComplete],
    *,
    data_dir: Path | str | None = None,
    output_dir: Path | str | None = None,
    filename: str = "otc_options.csv",
    encoding: str = "utf-8",
) -> Path:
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


def convert_and_write_otc_options(*, data_dir: Path | str | None = None, output_dir: Path | str | None = None) -> Path:
    items = convert_otc_options(data_dir=data_dir)
    return write_otc_options_csv(items, data_dir=data_dir, output_dir=output_dir)
