from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

from ...models.cross_currency_rate import CrossCurrencyRate as TargetCrossRate
from ...models import CrossRate as SrcCrossRate
from ..utils import default_data_dir, load_csv, ensure_output_dir, write_csv


def load_cross_rates(data_dir: Path | str | None = None) -> List[SrcCrossRate]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB file is semicolon separated and has a space before .csv in the filename
    return load_csv(data_dir / "CC_CROSS_RATES .csv", SrcCrossRate, delimiter=";")


def _get(d: dict, key: str) -> str | None:
    v = d.get(key)
    if v is None:
        return None
    return str(v).strip()


def _map_cross_rate_to_target(src: SrcCrossRate) -> TargetCrossRate | None:
    d = src.model_dump()  # type: ignore[assignment]

    currency = _get(d, "currency") or _get(d, "ccy")
    rate_val = _get(d, "crossRate") or _get(d, "cross_rate") or _get(d, "rate") or ""
    date = _get(d, "date") or ""

    if not currency or rate_val == "":
        return None

    try:
        rate = float(rate_val)
    except (TypeError, ValueError):
        return None

    return TargetCrossRate(currency=currency, cross_rate=rate, date=date)


def convert_cross_rates(*, data_dir: Path | str | None = None) -> List[TargetCrossRate]:
    rows = load_cross_rates(data_dir)
    result: List[TargetCrossRate] = []
    for r in rows:
        mapped = _map_cross_rate_to_target(r)
        if mapped is not None:
            result.append(mapped)
    return result


def write_cross_rates_csv(
    items: Sequence[TargetCrossRate],
    output_dir: Path | str | None = None,
    *, filename: str = "cross_rates.csv",
    encoding: str = "utf-8",
) -> Path:
    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename

    header = [
        "currency",
        "cross_rate",
        "date",
    ]

    def rows():
        for item in items:
            d = item.model_dump()
            yield [
                d.get("currency", ""),
                d.get("cross_rate", 0.0),
                d.get("date", ""),
            ]

    write_csv(rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_cross_rates(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    items = convert_cross_rates(data_dir=data_dir)
    return write_cross_rates_csv(items, output_dir=output_dir)
