from pydantic import BaseModel, Field, ConfigDict


class InstrumentType(BaseModel):
    id: str = Field(
        ..., description="Unique identifier for the instrument type", json_schema_extra={"unique": True}
    )
    name_de: str = ""
    sort_index_de: str = ""

    # Allow extra keys so we can keep source CSV columns like "name@de" and "sortIndex@de"
    model_config = ConfigDict(extra="allow")
