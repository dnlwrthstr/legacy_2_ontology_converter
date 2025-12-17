from pydantic import BaseModel, ConfigDict


class Quote(BaseModel):
    model_config = ConfigDict(extra="allow")
