from pydantic import BaseModel, ConfigDict


class InstrumentComplete(BaseModel):
    model_config = ConfigDict(extra="allow")
