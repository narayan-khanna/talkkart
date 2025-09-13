from typing import List, Optional
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession # type: ignore

from app.db.database import get_db_session
from app.schemas.order_schema import (
    CreateOrder,
    OrderResponse,
    OrderStatus
)
from app.services.order_service import OrderService

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

# POST /orders - Create new order
@router.post("/", response_model=OrderResponse, status_code=201)
async def create_order(
    order_data: CreateOrder,
    db: AsyncSession = Depends(get_db_session)
):
    return await OrderService.create_order(db, order_data)

# GET /orders/{id} - Get order by ID
@router.get("/{order_id}", response_model=OrderResponse)
async def get_order_by_id(
    order_id: int = Path(..., gt=0),
    db: AsyncSession = Depends(get_db_session)
):
    return await OrderService.get_order_by_id(db, order_id)

# GET /orders/user/{user_id}?status=SHIPPED
@router.get("/user/{user_id}", response_model=List[OrderResponse])
async def get_orders_by_user(
    user_id: int = Path(..., gt=0),
    status: Optional[OrderStatus] = Query(None),
    db: AsyncSession = Depends(get_db_session)
):
    return await OrderService.get_orders_by_user(db, user_id, status)

# PUT /orders/{order_id}/status - Update status
@router.put("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int = Path(..., gt=0),
    new_status: OrderStatus = Query(...),
    db: AsyncSession = Depends(get_db_session)
):
    return await OrderService.update_order_status(db, order_id, new_status)
