from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    category: str
    stock: int

class ProductCreate(ProductBase):
    pass

class ProductUpdate(ProductBase):
    is_active: bool = Field(default=True)

class ProductOut(ProductBase):
    id: int
    is_active: bool

    class Config:
        orm_mode = True
        from_attributes = True


class SearchRequest(BaseModel):
    product_name: str
    k: Optional[int] = 5
    description: Optional[str] = None



class ProductHit(BaseModel):
    id: str
    name: Optional[str]
    description: Optional[str]
    category: Optional[str]
    price: Optional[float]
    stock: Optional[int]
    is_active: Optional[bool]
    score: float
    payload: Dict[str, Any]
