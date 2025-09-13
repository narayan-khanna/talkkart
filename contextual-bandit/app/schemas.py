# app/schemas.py
from pydantic import BaseModel, Field
from typing import Dict, List, Any


class QueryRequest(BaseModel):
    query: str = Field(
        ...,
        examples=["Looking for a red leather jacket asap, any discounts?"]
    )
    k: int = Field(
        3,
        description="Number of top actions to return"
    )

class QueryResponse(BaseModel):
    persona: str
    features: Dict[str, Any]
    actions: List[str]

class FeedbackRequest(BaseModel):
    persona: str
    features: Dict[str, Any]
    action: str
    reward: int = Field(..., ge=0, le=1, description="1 for success (click/purchase), 0 otherwise")
