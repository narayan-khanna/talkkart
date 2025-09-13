from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
from uuid import UUID

# Base for common attributes (like Create/Update)
class CartItemBase(BaseModel):
    product_id: int = Field(..., gt=0)
    product_name: str = Field(..., min_length=1)
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)

# For creating a cart item (POST /cart/item)
class CartItemCreate(CartItemBase):
    pass

# For updating quantity (PUT /cart/item)
class CartItemUpdate(BaseModel):
    quantity: int = Field(..., gt=0)

# Response schema for each item
class CartItemResponse(CartItemBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Full cart response (GET /cart/{user_id})
class CartResponse(BaseModel):
    id: int
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    items: List[CartItemResponse]

    class Config:
        from_attributes = True
