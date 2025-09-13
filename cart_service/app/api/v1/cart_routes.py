from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.schemas.cart_schema import (
    CartItemCreate, CartItemUpdate, CartResponse, CartItemResponse
)
from app.services.cart_service import CartService
from app.db.session import get_db

router = APIRouter(prefix="/cart", tags=["Cart"])

def get_cart_service(db: AsyncSession = Depends(get_db)) -> CartService:
    return CartService(db)


@router.get("/{user_id}", response_model=CartResponse)
async def get_cart(user_id: UUID, service: CartService = Depends(get_cart_service)):
    return await service.get_cart(user_id)


@router.post("/{user_id}/item", response_model=CartItemResponse, status_code=status.HTTP_201_CREATED)
async def add_item(
    user_id: UUID,
    item: CartItemCreate,
    service: CartService = Depends(get_cart_service)
):
    return await service.add_item(user_id, item)


@router.put("/{user_id}/item/{item_id}", response_model=CartItemResponse)
async def update_item(
    user_id: UUID,
    item_id: int,
    update: CartItemUpdate,
    service: CartService = Depends(get_cart_service)
):
    return await service.update_item(user_id, item_id, update)


@router.delete("/{user_id}/item/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_item(
    user_id: UUID,
    item_id: int,
    service: CartService = Depends(get_cart_service)
):
    await service.remove_item(user_id, item_id)
    return {"detail": "Item removed"}


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def clear_cart(
    user_id: UUID,
    service: CartService = Depends(get_cart_service)
):
    await service.clear_cart(user_id)
    return {"detail": "Cart cleared"}
