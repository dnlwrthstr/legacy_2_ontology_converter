from pydantic import BaseModel, ConfigDict


class UltimateIssuer(BaseModel):
    model_config = ConfigDict(extra="allow")
