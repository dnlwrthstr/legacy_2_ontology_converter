from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Iterable, List, Sequence, Type, TypeVar, Dict, Any

from pydantic import BaseModel

from ..models import (
    CrossRate,
    InstrumentComplete,
    InstrumentUpdate,
    UltimateIssuer,
    InstrumentType,
    ListingComplete,
    Quote,
    TradingPlace,
)

from ..config import settings
from ..models.instrument import Instrument as TargetInstrument
from ..models.instrument_type import InstrumentType as TargetInstrumentType
from .utils import default_data_dir as _default_data_dir_util, load_csv as _load_csv_util
from .szkb import instruments as _inst_mod
from .szkb import instrument_types as _inst_types_mod
from .szkb import listings as _listings_mod
from .szkb import trading_venues as _tv_mod
from .szkb import quotes as _quotes_mod
from .szkb import cross_rates as _cr_mod


T = TypeVar("T", bound=BaseModel)


def _default_data_dir() -> Path:
    """Wrapper around shared default_data_dir utility."""
    return _default_data_dir_util()


def _load_csv(path: Path, model: Type[T], *, encoding: str = "utf-8", delimiter: str = ",") -> List[T]:
    """Wrapper around shared load_csv utility."""
    return _load_csv_util(path, model, encoding=encoding, delimiter=delimiter)


def load_cross_rates(data_dir: Path | str | None = None) -> List[CrossRate]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    # Note: filename contains a space before .csv in the provided listing
    # SZKB file is semicolon separated
    return _load_csv(data_dir / "CC_CROSS_RATES .csv", CrossRate, delimiter=";")


def load_instruments_complete(data_dir: Path | str | None = None) -> List[InstrumentComplete]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    # SZKB files are semicolon separated
    return _load_csv(data_dir / "IN_INSTRUMENTS_COMPLETE.csv", InstrumentComplete, delimiter=";")


def load_instruments_update(data_dir: Path | str | None = None) -> List[InstrumentUpdate]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    return _load_csv(data_dir / "IN_INSTRUMENTS_UPDATE.csv", InstrumentUpdate)


def load_ultimate_issuers(data_dir: Path | str | None = None) -> List[UltimateIssuer]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    return _load_csv(data_dir / "IN_ULTIMATE_ISSUERS.csv", UltimateIssuer)


def load_instrument_types(data_dir: Path | str | None = None) -> List[InstrumentType]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    # SZKB file is semicolon separated
    return _load_csv(data_dir / "IT_TYPES.csv", InstrumentType, delimiter=";")


def load_listings_complete(data_dir: Path | str | None = None) -> List[ListingComplete]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    # SZKB file is semicolon separated
    return _load_csv(data_dir / "LS_LISTINGS_COMPLETE.csv", ListingComplete, delimiter=";")


def load_quotes(data_dir: Path | str | None = None) -> List[Quote]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    # Note: filename contains a space before .csv in the provided listing
    # SZKB file is semicolon separated
    return _load_csv(data_dir / "QT_QUOTES .csv", Quote, delimiter=";")


def load_trading_places(data_dir: Path | str | None = None) -> List[TradingPlace]:
    data_dir = Path(data_dir) if data_dir else _default_data_dir()
    # SZKB file is semicolon separated
    return _load_csv(data_dir / "TP_TRADINGPLACES.csv", TradingPlace, delimiter=";")


def load_all_szkb(data_dir: Path | str | None = None) -> dict[str, list[BaseModel]]:
    """Load all SZKB datasets and return a dict keyed by dataset name."""
    return {
        "cross_rates": load_cross_rates(data_dir),
        "instruments_complete": load_instruments_complete(data_dir),
        "instruments_update": load_instruments_update(data_dir),
        "ultimate_issuers": load_ultimate_issuers(data_dir),
        "instrument_types": load_instrument_types(data_dir),
        "listings_complete": load_listings_complete(data_dir),
        "quotes": load_quotes(data_dir),
        "trading_places": load_trading_places(data_dir),
    }


# -------------------------
# Converters to internal models
# -------------------------

def _map_instrument_complete_to_target(
    src: InstrumentComplete,
    *,
    instrument_types_lu: Dict[str, str] | None = None,
) -> TargetInstrument | None:
    # Delegate to modular implementation
    return _inst_mod._map_instrument_complete_to_target(  # type: ignore[attr-defined]
        src, instrument_types_lu=instrument_types_lu
    )


def convert_instruments_complete(
    *, data_dir: Path | str | None = None
) -> List[TargetInstrument]:
    return _inst_mod.convert_instruments_complete(data_dir=data_dir)


def write_instruments_csv(
    instruments: Sequence[TargetInstrument],
    output_dir: Path | str | None = None,
    *, filename: str = "instruments.csv",
    encoding: str = "utf-8",
) -> Path:
    return _inst_mod.write_instruments_csv(
        instruments, output_dir=output_dir, filename=filename, encoding=encoding
    )


def convert_and_write_instruments(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    return _inst_mod.convert_and_write_instruments(data_dir=data_dir, output_dir=output_dir)


# -------------------------
# Instrument Types pipeline
# -------------------------

def _map_instrument_type_to_target(src: InstrumentType) -> TargetInstrumentType | None:
    return _inst_types_mod._map_instrument_type_to_target(src)  # type: ignore[attr-defined]


def convert_instrument_types(*, data_dir: Path | str | None = None) -> List[TargetInstrumentType]:
    return _inst_types_mod.convert_instrument_types(data_dir=data_dir)


def write_instrument_types_csv(
    instrument_types: Sequence[TargetInstrumentType],
    output_dir: Path | str | None = None,
    *, filename: str = "instrument_types.csv",
    encoding: str = "utf-8",
) -> Path:
    return _inst_types_mod.write_instrument_types_csv(
        instrument_types, output_dir=output_dir, filename=filename, encoding=encoding
    )


def convert_and_write_instrument_types(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    return _inst_types_mod.convert_and_write_instrument_types(
        data_dir=data_dir, output_dir=output_dir
    )


# -------------------------
# Listings pipeline
# -------------------------

def _map_listing_complete_to_target(src: ListingComplete):
    return _listings_mod._map_listing_complete_to_target(src)  # type: ignore[attr-defined]


def convert_listings_complete(*, data_dir: Path | str | None = None):
    return _listings_mod.convert_listings_complete(data_dir=data_dir)


def write_listings_csv(
    listings, output_dir: Path | str | None = None, *, filename: str = "listings.csv", encoding: str = "utf-8"
) -> Path:
    return _listings_mod.write_listings_csv(
        listings, output_dir=output_dir, filename=filename, encoding=encoding
    )


def convert_and_write_listings(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    return _listings_mod.convert_and_write_listings(data_dir=data_dir, output_dir=output_dir)


# -------------------------
# Trading Venues pipeline
# -------------------------

def _map_trading_place_to_target(src: TradingPlace):
    return _tv_mod._map_trading_place_to_target(src)  # type: ignore[attr-defined]


def convert_trading_places(*, data_dir: Path | str | None = None):
    return _tv_mod.convert_trading_places(data_dir=data_dir)


def write_trading_venues_csv(
    venues, output_dir: Path | str | None = None, *, filename: str = "trading_venues.csv", encoding: str = "utf-8"
) -> Path:
    return _tv_mod.write_trading_venues_csv(
        venues, output_dir=output_dir, filename=filename, encoding=encoding
    )


def convert_and_write_trading_venues(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    return _tv_mod.convert_and_write_trading_venues(data_dir=data_dir, output_dir=output_dir)


# -------------------------
# Quotes pipeline
# -------------------------

def _map_quote_to_target(src: Quote):
    return _quotes_mod._map_quote_to_target(src)  # type: ignore[attr-defined]


def convert_quotes(*, data_dir: Path | str | None = None):
    return _quotes_mod.convert_quotes(data_dir=data_dir)


def write_quotes_csv(
    quotes, output_dir: Path | str | None = None, *, filename: str = "quotes.csv", encoding: str = "utf-8"
) -> Path:
    return _quotes_mod.write_quotes_csv(
        quotes, output_dir=output_dir, filename=filename, encoding=encoding
    )


def convert_and_write_quotes(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    return _quotes_mod.convert_and_write_quotes(data_dir=data_dir, output_dir=output_dir)


# -------------------------
# Cross Rates pipeline
# -------------------------

def _map_cross_rate_to_target(src: CrossRate):
    return _cr_mod._map_cross_rate_to_target(src)  # type: ignore[attr-defined]


def convert_cross_rates(*, data_dir: Path | str | None = None):
    return _cr_mod.convert_cross_rates(data_dir=data_dir)


def write_cross_rates_csv(
    items, output_dir: Path | str | None = None, *, filename: str = "cross_rates.csv", encoding: str = "utf-8"
) -> Path:
    return _cr_mod.write_cross_rates_csv(
        items, output_dir=output_dir, filename=filename, encoding=encoding
    )


def convert_and_write_cross_rates(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    return _cr_mod.convert_and_write_cross_rates(data_dir=data_dir, output_dir=output_dir)
