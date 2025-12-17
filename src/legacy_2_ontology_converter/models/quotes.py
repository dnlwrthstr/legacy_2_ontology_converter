from pydantic import BaseModel, Field


class Quote(BaseModel):
    instrument_id: str = Field(..., description="Instrument identifier this quote belongs to")
    listing_id: str = Field(..., description="Listing identifier this quote belongs to")
    quote: float = Field(..., description="Last price/quote value")
    quote_date: str = Field(..., description="Timestamp of the quote in ISO-8601")
