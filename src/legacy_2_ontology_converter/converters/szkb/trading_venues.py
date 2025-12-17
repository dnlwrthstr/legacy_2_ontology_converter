from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

from ...models.trading_venue import TradingVenue as TargetTradingVenue
from ...models import TradingPlace as SrcTradingPlace
from ..utils import default_data_dir, load_csv, ensure_output_dir, write_csv


def load_trading_places(data_dir: Path | str | None = None) -> List[SrcTradingPlace]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB file is semicolon separated
    return load_csv(data_dir / "TP_TRADINGPLACES.csv", SrcTradingPlace, delimiter=";")


def _map_trading_place_to_target(src: SrcTradingPlace) -> TargetTradingVenue | None:
    d = src.model_dump()  # type: ignore[assignment]

    def _get_str(key: str) -> str:
        val = d.get(key)
        if val is None:
            return ""
        return str(val).strip()

    id_ = _get_str("id")
    if not id_:
        return None
    legal_name = _get_str("name@de") or _get_str("name")

    return TargetTradingVenue(
        id=id_,
        legal_name=legal_name,
    )


def convert_trading_places(*, data_dir: Path | str | None = None) -> List[TargetTradingVenue]:
    rows = load_trading_places(data_dir)
    result: List[TargetTradingVenue] = []
    for r in rows:
        mapped = _map_trading_place_to_target(r)
        if mapped is not None:
            result.append(mapped)
    return result


def write_trading_venues_csv(
    venues: Sequence[TargetTradingVenue],
    output_dir: Path | str | None = None,
    *, filename: str = "trading_venues.csv",
    encoding: str = "utf-8",
) -> Path:
    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename
    header = [
        "id",
        "legal_name",
    ]

    def rows():
        for v in venues:
            d = v.model_dump()
            yield [
                d["id"],
                d.get("legal_name", ""),
            ]

    write_csv(rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_trading_venues(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    venues = convert_trading_places(data_dir=data_dir)
    return write_trading_venues_csv(venues, output_dir=output_dir)
