from pydantic import BaseModel, ConfigDict


class CrossRate(BaseModel):
    # Accept all fields from source CSV for now
    model_config = ConfigDict(extra="allow")
