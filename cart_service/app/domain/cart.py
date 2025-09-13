from typing import Protocol
from uuid import UUID
from app.schemas.cart_schema import CartItemCreate, CartItemUpdate, CartResponse, CartItemResponse


class ICartService(Protocol):
    async def get_cart(self, user_id: UUID) -> CartResponse:
        ...

    async def add_item(self, user_id: UUID, item: CartItemCreate) -> CartItemResponse:
        ...

    async def update_item(self, user_id: UUID, item_id: int, update: CartItemUpdate) -> CartItemResponse:
        ...

    async def remove_item(self, user_id: UUID, item_id: int) -> None:
        ...

    async def clear_cart(self, user_id: UUID) -> None:
        ...
