from pydantic import BaseModel, ConfigDict


class TradingPlace(BaseModel):
    model_config = ConfigDict(extra="allow")
