from pydantic import BaseModel, Field

class Instrument(BaseModel):
    id: str = Field(..., description="Unique identifier for the instrument", json_schema_extra={"unique": True})
    isin: str = Field(..., description="ISIN", json_schema_extra={"unique": True})
    valor: str =  Field(..., description="Valor Number")
    ticker: str
    name: str
    short_name: str
    nominal_currency: str
    denomination: float
    nominal_amount: float
    issuer_id: str
    ultimate_issuer_id: str
    main_trading_place_id: str
    instrument_type_id: str = ""
