from pydantic import BaseModel

class IssuedBy(BaseModel):
    source_isin: str
    target_lei: str
