from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException, status
from app.domain.cart import ICartService
from app.db.models.cart import Cart, CartItem
from app.schemas.cart_schema import (
    CartItemCreate, CartItemUpdate,
    CartResponse, CartItemResponse
)
from loguru import logger
from sqlalchemy.orm import selectinload


class CartService(ICartService):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_cart(self, user_id: UUID) -> CartResponse:
        logger.info(f"Fetching cart for user_id={user_id}")

        # Try to fetch with selectinload to include items
        result = await self.db.execute(
            select(Cart)
            .options(selectinload(Cart.items))
            .where(Cart.user_id == user_id)
        )
        cart = result.scalars().first()

        # If not found, create a new cart and reload with selectinload
        if not cart:
            cart = Cart(user_id=user_id)
            self.db.add(cart)
            await self.db.commit()
            await self.db.refresh(cart)

            result = await self.db.execute(
                select(Cart)
                .options(selectinload(Cart.items))
                .where(Cart.id == cart.id)
            )
            cart = result.scalars().first()

        return CartResponse.from_orm(cart)

    async def add_item(self, user_id: UUID, item: CartItemCreate) -> CartItemResponse:
        logger.info(f"Adding item to cart: user_id={user_id}, product_id={item.product_id}")
        cart = await self._get_or_create_cart(user_id)
        # Check if item exists
        for existing_item in cart.items:
            if existing_item.product_id == item.product_id:
                raise HTTPException(status_code=400, detail="Product already in cart")

        new_item = CartItem(**item.model_dump(), cart_id=cart.id)
        self.db.add(new_item)
        await self.db.commit()
        await self.db.refresh(new_item)
        return CartItemResponse.from_orm(new_item)

    async def update_item(self, user_id: UUID, item_id: int, update: CartItemUpdate) -> CartItemResponse:
        logger.info(f"Updating item in cart: user_id={user_id}, item_id={item_id}")
        item = await self._get_item_owned_by_user(user_id, item_id)
        item.quantity = update.quantity
        await self.db.commit()
        await self.db.refresh(item)
        return CartItemResponse.from_orm(item)

    async def remove_item(self, user_id: UUID, item_id: int) -> None:
        logger.info(f"Removing item: user_id={user_id}, item_id={item_id}")
        item = await self._get_item_owned_by_user(user_id, item_id)
        await self.db.delete(item)
        await self.db.commit()

    async def clear_cart(self, user_id: UUID) -> None:
        logger.info(f"Clearing cart for user_id={user_id}")
        cart = await self._get_or_create_cart(user_id)
        for item in list(cart.items):
            await self.db.delete(item)
        await self.db.commit()

    async def _get_or_create_cart(self, user_id: UUID) -> Cart:
        result = await self.db.execute(
            select(Cart).options(selectinload(Cart.items)).where(Cart.user_id == user_id)
        )
        cart = result.scalars().first()
        if not cart:
            cart = Cart(user_id=user_id)
            self.db.add(cart)
            await self.db.commit()
            # reload with items
            result = await self.db.execute(
                select(Cart).options(selectinload(Cart.items)).where(Cart.id == cart.id)
            )
            cart = result.scalars().first()
        return cart

    async def _get_item_owned_by_user(self, user_id: UUID, item_id: int) -> CartItem:
        cart = await self._get_or_create_cart(user_id)
        item = next((item for item in cart.items if item.id == item_id), None)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found in cart")
        return item
