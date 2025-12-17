from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

from ...models.listing import Listing as TargetListing
from ...models import ListingComplete as SrcListingComplete
from ..utils import default_data_dir, load_csv, ensure_output_dir, write_csv


def load_listings_complete(data_dir: Path | str | None = None) -> List[SrcListingComplete]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB file is semicolon separated
    return load_csv(data_dir / "LS_LISTINGS_COMPLETE.csv", SrcListingComplete, delimiter=";")


def _to_bool(val: str | None) -> bool:
    if val is None:
        return False
    s = str(val).strip().lower()
    return s in {"1", "true", "yes", "y", "t"}


def _get_str(d: dict, key: str) -> str | None:
    v = d.get(key)
    if v is None:
        return None
    return str(v).strip()


def _map_listing_complete_to_target(src: SrcListingComplete) -> TargetListing | None:
    d = src.model_dump()  # type: ignore[assignment]

    id_ = _get_str(d, "listingId") or _get_str(d, "id")
    instrument_id = _get_str(d, "instrumentId") or ""
    trading_place_id = _get_str(d, "tradingPlaceId") or _get_str(d, "tradingPlace") or ""
    trading_currency = _get_str(d, "tradingCurrency") or ""
    ticker = _get_str(d, "tickerSymbol") or ""
    main = _to_bool(_get_str(d, "main"))
    main_for_trading_currency = _to_bool(_get_str(d, "mainForTradingCurrency"))

    min_lot_amount = _get_str(d, "minLotAmount")
    round_lot_amount = _get_str(d, "roundLotAmount")
    interest_calculation_type = _get_str(d, "interestCalculationType")
    pricing_notation_type = _get_str(d, "pricingNotationType")
    pricing_factor = _get_str(d, "pricingFactor")
    # Source column appears as "divid_yield" (typo in source)
    dividend_yield = _get_str(d, "divid_yield") or _get_str(d, "dividend_yield")

    if not id_:
        return None

    # Some sources encode combined ids like "<instrument_id>/<listing_id>"
    # Example: "10043/4411" → instrument_id=10043, id=4411
    if "/" in id_:
        parts = [p.strip() for p in id_.split("/") if p is not None]
        if len(parts) >= 2:
            # Prefer explicit instrument_id field if present; otherwise take the first part
            if not instrument_id:
                instrument_id = parts[0]
            # listing id is the last part (handles cases like a/b/c just in case)
            id_ = parts[-1]

    return TargetListing(
        id=id_,
        ticker=ticker or "",
        trading_place_id=trading_place_id,
        instrument_id=instrument_id,
        trading_currency=trading_currency,
        main=main,
        main_for_trading_currency=main_for_trading_currency,
        min_lot_amount=min_lot_amount,
        round_lot_amount=round_lot_amount,
        interest_calculation_type=interest_calculation_type,
        pricing_notation_type=pricing_notation_type,
        pricing_factor=pricing_factor,
        dividend_yield=dividend_yield,
    )


def convert_listings_complete(*, data_dir: Path | str | None = None) -> List[TargetListing]:
    rows = load_listings_complete(data_dir)
    result: List[TargetListing] = []
    for r in rows:
        mapped = _map_listing_complete_to_target(r)
        if mapped is not None:
            result.append(mapped)
    return result


def write_listings_csv(
    listings: Sequence[TargetListing],
    output_dir: Path | str | None = None,
    *, filename: str = "listings.csv",
    encoding: str = "utf-8",
) -> Path:
    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename

    header = [
        "id",
        "ticker",
        "trading_place_id",
        "instrument_id",
        "trading_currency",
        "main",
        "main_for_trading_currency",
        "min_lot_amount",
        "round_lot_amount",
        "interest_calculation_type",
        "pricing_notation_type",
        "pricing_factor",
        "dividend_yield",
    ]

    def rows():
        for item in listings:
            d = item.model_dump()
            yield [
                d["id"],
                d.get("ticker", ""),
                d.get("trading_place_id", ""),
                d.get("instrument_id", ""),
                d.get("trading_currency", ""),
                d.get("main", False),
                d.get("main_for_trading_currency", False),
                d.get("min_lot_amount", ""),
                d.get("round_lot_amount", ""),
                d.get("interest_calculation_type", ""),
                d.get("pricing_notation_type", ""),
                d.get("pricing_factor", ""),
                d.get("dividend_yield", ""),
            ]

    write_csv(rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_listings(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    items = convert_listings_complete(data_dir=data_dir)
    return write_listings_csv(items, output_dir=output_dir)
