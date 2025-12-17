from pydantic import BaseModel, ConfigDict


class ListingComplete(BaseModel):
    model_config = ConfigDict(extra="allow")
