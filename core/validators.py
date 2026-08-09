from pydantic import BaseModel, Field, field_validator
from typing import List

class ColumnMetadata(BaseModel):
    column: str
    description: str
    semantic_type: str
    business_meaning: str
    pii: bool
    confidence: float = Field(ge=0.0, le=1.0)
    data_quality_notes: List[str] = []

    @field_validator('confidence')
    def check_confidence(cls, v):
        if v < 0 or v > 1:
            raise ValueError("Confidence must be between 0 and 1")
        return v

class DataDictionary(BaseModel):
    dictionary: List[ColumnMetadata]
    suggested_queries: List[dict]
