from pydantic import BaseModel, ConfigDict


class InstrumentUpdate(BaseModel):
    model_config = ConfigDict(extra="allow")
