from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

from ...models.instrument_type import InstrumentType as TargetInstrumentType
from ...models import InstrumentType as SrcInstrumentType
from ..utils import default_data_dir, load_csv, ensure_output_dir, write_csv


def load_instrument_types(data_dir: Path | str | None = None) -> List[SrcInstrumentType]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB file is semicolon separated
    return load_csv(data_dir / "IT_TYPES.csv", SrcInstrumentType, delimiter=";")


def _map_instrument_type_to_target(src: SrcInstrumentType) -> TargetInstrumentType | None:
    d = src.model_dump()  # type: ignore[assignment]

    def _get_str(key: str) -> str:
        val = d.get(key)
        if val is None:
            return ""
        return str(val).strip()

    id_ = _get_str("id")
    if not id_:
        return None
    name_de = _get_str("name@de") or _get_str("name")
    sort_index_de = _get_str("sortIndex@de")

    return TargetInstrumentType(
        id=id_,
        name_de=name_de,
        sort_index_de=sort_index_de,
        **{"name@de": name_de, "sortIndex@de": sort_index_de},
    )


def convert_instrument_types(*, data_dir: Path | str | None = None) -> List[TargetInstrumentType]:
    rows = load_instrument_types(data_dir)
    result: List[TargetInstrumentType] = []
    for r in rows:
        mapped = _map_instrument_type_to_target(r)
        if mapped is not None:
            result.append(mapped)
    return result


def write_instrument_types_csv(
    instrument_types: Sequence[TargetInstrumentType],
    output_dir: Path | str | None = None,
    *, filename: str = "instrument_types.csv",
    encoding: str = "utf-8",
) -> Path:
    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename
    header = [
        "id",
        "name_de",
        "sort_index_de",
        "name@de",
        "sortIndex@de",
    ]

    def rows():
        for it in instrument_types:
            d = it.model_dump()
            yield [
                d["id"],
                d.get("name_de", ""),
                d.get("sort_index_de", ""),
                d.get("name@de", ""),
                d.get("sortIndex@de", ""),
            ]

    write_csv(rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_instrument_types(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    items = convert_instrument_types(data_dir=data_dir)
    return write_instrument_types_csv(items, output_dir=output_dir)
