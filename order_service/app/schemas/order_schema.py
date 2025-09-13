from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


# Enum same as SQLAlchemy's OrderStatus
class OrderStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


# --------- Order Item Schemas ---------

class BaseOrderItem(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    price: Decimal = Field(..., gt=0)

class CreateOrderItem(BaseOrderItem):
    pass

class OrderItemResponse(BaseOrderItem):
    id: int
    order_id: int

    class Config:
        orm_mode = True
        from_attributes = True


# --------- Order Schemas ---------

class CreateOrder(BaseModel):
    user_id: int = Field(..., gt=0)
    items: List[CreateOrderItem]

class OrderResponse(BaseModel):
    id: int
    user_id: int
    status: OrderStatus
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse]

    class Config:
        orm_mode = True
        from_attributes = True
