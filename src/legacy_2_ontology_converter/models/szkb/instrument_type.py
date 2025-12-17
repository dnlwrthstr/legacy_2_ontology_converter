from pydantic import BaseModel, ConfigDict


class InstrumentType(BaseModel):
    model_config = ConfigDict(extra="allow")
