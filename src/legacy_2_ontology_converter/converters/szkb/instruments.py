from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

from ...models.instrument import Instrument as TargetInstrument
from ...models import InstrumentComplete
from ...models import InstrumentType as SrcInstrumentType
from ..utils import default_data_dir, load_csv, ensure_output_dir, write_csv


def load_instruments_complete(data_dir: Path | str | None = None) -> List[InstrumentComplete]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB file is semicolon separated
    return load_csv(data_dir / "IN_INSTRUMENTS_COMPLETE.csv", InstrumentComplete, delimiter=";")


def load_instrument_types(data_dir: Path | str | None = None) -> List[SrcInstrumentType]:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    # SZKB file is semicolon separated
    return load_csv(data_dir / "IT_TYPES.csv", SrcInstrumentType, delimiter=";")


def _map_instrument_complete_to_target(
    src: InstrumentComplete,
    *,
    instrument_types_lu: Dict[str, str] | None = None,
) -> TargetInstrument | None:
    d = src.model_dump()  # type: ignore[assignment]

    def _get(key: str) -> str | None:
        val = d.get(key)
        if val is None:
            return None
        if isinstance(val, str):
            return val.strip()
        return str(val)

    def _get_float(key: str) -> float:
        val = _get(key)
        if val is None or val == "":
            return 0.0
        try:
            return float(val)
        except (TypeError, ValueError):
            return 0.0

    id_ = _get("id")
    isin = _get("isin")
    valor = _get("valorenNr") or _get("valorenNr")
    ticker = _get("tickerSymbol") or ""
    name = _get("name@de") or _get("name") or ""
    short_name = _get("shortName@de") or _get("shortName") or name
    nominal_currency = _get("nominalCurrency") or ""
    denomination = _get_float("denomination")
    nominal_amount = _get_float("nominalAmount")
    issuer_id = _get("issuerId") or ""
    ultimate_issuer_id = _get("ultimateIssuer") or ""
    main_trading_place_id = _get("mainTradingPlace") or _get("mainTradingPlaceId") or ""
    inst_type_id = (_get("instrumentType") or "").strip()
    if instrument_types_lu and inst_type_id:
        _ = instrument_types_lu.get(inst_type_id, "")

    if not id_ or not isin:
        return None

    return TargetInstrument(
        id=id_,
        isin=isin,
        valor=valor or "",
        ticker=ticker,
        name=name,
        short_name=short_name or "",
        nominal_currency=nominal_currency,
        denomination=denomination,
        nominal_amount=nominal_amount,
        issuer_id=issuer_id,
        ultimate_issuer_id=ultimate_issuer_id,
        main_trading_place_id=main_trading_place_id,
        instrument_type_id=inst_type_id,
    )


def convert_instruments_complete(*, data_dir: Path | str | None = None) -> List[TargetInstrument]:
    rows = load_instruments_complete(data_dir)
    types = load_instrument_types(data_dir)
    inst_type_lu: Dict[str, str] = {}
    for t in types:
        td = t.model_dump()  # type: ignore[assignment]
        tid = str(td.get("id", "")).strip()
        tname = ""
        if "name@de" in td and td["name@de"] is not None:
            tname = str(td["name@de"]).strip()
        elif "name" in td and td["name"] is not None:
            tname = str(td["name"]).strip()
        if tid:
            inst_type_lu[tid] = tname
    result: List[TargetInstrument] = []
    for r in rows:
        mapped = _map_instrument_complete_to_target(r, instrument_types_lu=inst_type_lu)
        if mapped is not None:
            result.append(mapped)
    return result


def write_instruments_csv(
    instruments: Sequence[TargetInstrument],
    output_dir: Path | str | None = None,
    *, filename: str = "instruments.csv",
    encoding: str = "utf-8",
) -> Path:
    out_dir = ensure_output_dir(output_dir)
    path = out_dir / filename
    header = [
        "id",
        "isin",
        "valor",
        "ticker",
        "name",
        "short_name",
        "nominal_currency",
        "denomination",
        "nominal_amount",
        "issuer_id",
        "ultimate_issuer_id",
        "main_trading_place_id",
        "instrument_type_id",
        "instrumentType",
    ]

    def rows():
        for inst in instruments:
            d = inst.model_dump()
            d["instrumentType"] = inst.instrument_type_id
            yield [
                d["id"],
                d["isin"],
                d.get("valor", ""),
                d.get("ticker", ""),
                d.get("name", ""),
                d.get("short_name", ""),
                d.get("nominal_currency", ""),
                d.get("denomination", 0.0),
                d.get("nominal_amount", 0.0),
                d.get("issuer_id", ""),
                d.get("ultimate_issuer_id", ""),
                d.get("main_trading_place_id", ""),
                d.get("instrument_type_id", ""),
                d.get("instrumentType", ""),
            ]

    write_csv(rows(), output_file=path, header=header, encoding=encoding)
    return path


def convert_and_write_instruments(
    *, data_dir: Path | str | None = None, output_dir: Path | str | None = None
) -> Path:
    instruments = convert_instruments_complete(data_dir=data_dir)
    return write_instruments_csv(instruments, output_dir=output_dir)
