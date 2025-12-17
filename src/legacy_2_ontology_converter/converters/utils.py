from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple, Type, TypeVar

from pydantic import BaseModel

from ..config import settings

T = TypeVar("T", bound=BaseModel)


def default_data_dir() -> Path:
    """Resolve a sensible default data directory for SZKB files.

    Priority:
    1) SZKB_DIR environment variable (via settings)
    2) A "data/szkb" folder found by walking up from the current working directory
    3) A "data/szkb" folder relative to the source tree (works in editable installs)
    """

    # 1) Environment variable
    if settings.szkb_dir:
        env_path = Path(settings.szkb_dir).expanduser().resolve()
        if env_path.exists():
            return env_path

    # Helper: walk upwards from a starting path to find "data/szkb"
    def _find_upwards(start: Path) -> Path | None:
        start = start.resolve()
        for parent in (start, *start.parents):
            candidate = parent / "data" / "szkb"
            if candidate.exists():
                return candidate
        return None

    # 2) Try from current working directory
    cwd_candidate = _find_upwards(Path.cwd())
    if cwd_candidate is not None:
        return cwd_candidate

    # 3) Try relative to where this file lives (works when running from source tree)
    source_root = Path(__file__).resolve()
    src_candidate = _find_upwards(source_root)
    if src_candidate is not None:
        return src_candidate

    # Fallback to a conventional relative path (may not exist)
    return Path("data") / "szkb"


def load_csv(path: Path, model: Type[T], *, encoding: str = "utf-8", delimiter: str = ",") -> List[T]:
    """Load a CSV file into a list of Pydantic model instances.

    The target model should allow extra fields for now (skeleton models do),
    so we pass each row as-is and let the user refine schemas later.
    """
    items: List[T] = []
    with path.open("r", encoding=encoding, newline="") as f:
        # Some SZKB CSVs include a preamble and dataset name before the header row.
        # We scan for the first non-comment line that looks like a header (contains the delimiter).
        lines = f.readlines()
        header_idx = None
        for idx, line in enumerate(lines):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            # pick the first line that looks like a delimited header
            if delimiter in s:
                header_idx = idx
                break
        if header_idx is None:
            # Fallback to beginning
            header_idx = 0

        csv_text = "".join(lines[header_idx:])
        reader = csv.DictReader(io.StringIO(csv_text), delimiter=delimiter)
        for raw in reader:
            # Normalize keys by stripping BOM/spaces; keep values as-is; drop None-key entries
            row: Dict[str, Any] = {}
            for k, v in raw.items():
                if k is None:
                    continue
                key = k.strip() if isinstance(k, str) else k
                row[key] = v
            items.append(model(**row))
    return items


def ensure_output_dir(path: Path | str | None) -> Path:
    p = Path(path) if path else Path("data") / "szkb" / "neo4j"
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_csv(
    rows: Iterable[Sequence[str] | Dict[str, Any]],
    *,
    output_file: Path,
    header: Sequence[str] | None = None,
    encoding: str = "utf-8",
) -> None:
    """Simple CSV writer.

    If header is provided, rows must be sequences whose order matches header.
    If rows are dicts and header is None, header will be inferred from the first row's keys.
    """
    # Peek first row to decide writing strategy
    iterator = iter(rows)
    try:
        first = next(iterator)
    except StopIteration:
        first = None

    with output_file.open("w", encoding=encoding, newline="") as f:
        if isinstance(first, dict):
            hdr = list(first.keys()) if header is None else list(header)
            w = csv.DictWriter(f, fieldnames=hdr)
            w.writeheader()
            if first is not None:
                w.writerow(first)
            for row in iterator:
                w.writerow(row)  # type: ignore[arg-type]
        else:
            hdr = header
            w = csv.writer(f)
            if hdr:
                w.writerow(hdr)
            if first is not None:
                w.writerow(first)  # type: ignore[arg-type]
            for row in iterator:
                w.writerow(row)  # type: ignore[arg-type]
