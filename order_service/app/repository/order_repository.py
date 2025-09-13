from typing import List, Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from sqlalchemy.orm import selectinload

from app.db.models import Order, OrderItem, OrderStatus
from app.schemas.order_schema import CreateOrder, CreateOrderItem


class OrderRepository:

    @staticmethod
    async def create_order(db: AsyncSession, order_data: CreateOrder) -> Order:
        """Creates a new order and its associated items in the database."""
        # Calculate total price, providing a Decimal('0.0') as the start
        # value for sum() to ensure type consistency even with empty item lists.
        total_amount = sum(
            (item.price * item.quantity for item in order_data.items),
            start=Decimal("0.0")
        )

        new_order = Order(
            user_id=order_data.user_id,
            total_amount=total_amount,
            status=OrderStatus.PENDING
        )
        db.add(new_order)
        await db.flush()  # Flushes to the DB to generate the new_order.id

        # Create OrderItem objects if there are any items in the order
        if order_data.items:
            items = [
                OrderItem(
                    order_id=new_order.id,
                    product_id=item.product_id,
                    quantity=item.quantity,
                    price=item.price
                )
                for item in order_data.items
            ]
            db.add_all(items)

        await db.commit()
        await db.refresh(new_order, attribute_names=["items"]) # Also refresh the items relationship
        return new_order

    @staticmethod
    async def get_order_by_id(db: AsyncSession, order_id: int) -> Optional[Order]:
        """Retrieves a single order by its ID, eagerly loading its items."""
        result = await db.execute(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.items))
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_orders_by_user(
        db: AsyncSession,
        user_id: int,
        status: Optional[OrderStatus] = None
    ) -> List[Order]:
        """Retrieves all orders for a given user, with an optional status filter."""
        query = (
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc()) # Good practice to have a consistent order
        )
        if status:
            query = query.where(Order.status == status)

        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def update_order_status(
        db: AsyncSession,
        order_id: int,
        new_status: OrderStatus
    ) -> Optional[Order]:
        """Updates the status of an order and returns the updated order."""
        # This statement updates the DB but doesn't return the model
        await db.execute(
            update(Order)
            .where(Order.id == order_id)
            .values(status=new_status)
        )
        await db.commit()
        # We fetch the order again to return the updated object
        return await OrderRepository.get_order_by_id(db, order_id)
