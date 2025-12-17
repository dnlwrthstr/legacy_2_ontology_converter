from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

from ...models.quotes import Quote as TargetQuote
from ...models import Quote as SrcQuote
from ..utils import default_data_dir, load_csv, ensure_output_dir, write_csv


def load_quotes(data_dir: Path | str | None = None) -> List[SrcQuote]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB quotes file is semicolon separated and has a space before .csv in the filename
    return load_csv(data_dir / "QT_QUOTES .csv", SrcQuote, delimiter=";")


def _get(d: dict, key: str) -> str | None:
    v = d.get(key)
    if v is None:
        return None
    return str(v).strip()


def _map_quote_to_target(src: SrcQuote) -> TargetQuote | None:
    d = src.model_dump()  # type: ignore[assignment]

    listing_id_raw = _get(d, "listingId") or _get(d, "listing_id")
    instrument_id = _get(d, "instrumentId") or _get(d, "instrument_id") or ""
    quote_val = _get(d, "quote") or ""
    quote_date = _get(d, "quoteDate") or _get(d, "quote_date") or ""

    if not listing_id_raw or quote_val == "":
        return None

    # Handle composite key in listing id like "<instrument_id>/<listing_id>"
    listing_id = listing_id_raw
    if "/" in listing_id_raw:
        parts = [p.strip() for p in listing_id_raw.split("/") if p is not None]
        if len(parts) >= 2:
            # Prefer explicit instrument id if provided; otherwise take the first part
            if not instrument_id:
                instrument_id = parts[0]
            # listing id is the last part
            listing_id = parts[-1]

    try:
        q = float(quote_val)
    except (TypeError, ValueError):
        # Skip rows with non-numeric quotes
        return None

    # If instrument_id is still missing, we cannot construct a valid Quote model
    if not instrument_id:
        return None

    return TargetQuote(
        instrument_id=instrument_id,
        listing_id=listing_id,
        quote=q,
        quote_date=quote_date,
    )


def convert_quotes(*, data_dir: Path | str | None = None) -> List[TargetQuote]:
    rows = load_quotes(data_dir)
    result: List[TargetQuote] = []
    for r in rows:
        mapped = _map_quote_to_target(r)
        if mapped is not None:
            result.append(mapped)
    return result


def write_quotes_csv(
    quotes: Sequence[TargetQuote],
    output_dir: Path | str | None = None,
    *, filename: str = "quotes.csv",
    encoding: str = "utf-8",
) -> Path:
    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename

    header = [
        "instrument_id",
        "listing_id",
        "quote",
        "quote_date",
    ]

    def rows():
        for item in quotes:
            d = item.model_dump()
            yield [
                d["instrument_id"],
                d["listing_id"],
                d.get("quote", 0.0),
                d.get("quote_date", ""),
            ]

    write_csv(rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_quotes(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    items = convert_quotes(data_dir=data_dir)
    return write_quotes_csv(items, output_dir=output_dir)
