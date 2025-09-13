from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from loguru import logger

from app.repository.order_repository import OrderRepository
from app.schemas.order_schema import (
    CreateOrder,
    OrderResponse,
    OrderStatus as SchemaStatus,  # Import schema enum with an alias
)
from app.db.models import Order, OrderStatus as ModelStatus # Import model enum with an alias


class OrderService:

    @staticmethod
    async def create_order(
        db: AsyncSession,
        order_data: CreateOrder
    ) -> OrderResponse:
        """Validates and creates a new order."""

        if not order_data.items:
            logger.warning("Attempted to create order with no items")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Order must contain at least one item"
            )

        for item in order_data.items:
            if item.quantity <= 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid quantity {item.quantity} for product {item.product_id}"
                )

        try:
            order: Order = await OrderRepository.create_order(db, order_data)
            logger.info(f"Order {order.id} created for user {order.user_id}")
            # Pydantic V2 uses `model_validate` instead of `from_orm`
            return OrderResponse.from_orm(order)

        except Exception as e:
            logger.error(f"Failed to create order for user {order_data.user_id}: {str(e)}")
            # Avoid leaking internal error details to the client
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred while creating the order."
            )

    @staticmethod
    async def get_order_by_id(
        db: AsyncSession,
        order_id: int
    ) -> OrderResponse:
        """Retrieves an order by its ID."""
        order = await OrderRepository.get_order_by_id(db, order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_id} not found"
            )
        return OrderResponse.from_orm(order)

    @staticmethod
    async def get_orders_by_user(
        db: AsyncSession,
        user_id: int,
        status_filter: Optional[SchemaStatus] = None
    ) -> List[OrderResponse]:
        """Retrieves orders for a user, with an optional status filter."""

        # Convert the schema enum to the model enum before passing to the repository
        model_status_filter: Optional[ModelStatus] = None
        if status_filter:
            model_status_filter = ModelStatus(status_filter.value)

        orders = await OrderRepository.get_orders_by_user(db, user_id, model_status_filter)
        return [OrderResponse.from_orm(order) for order in orders]

    @staticmethod
    async def update_order_status(
        db: AsyncSession,
        order_id: int,
        new_status: SchemaStatus
    ) -> OrderResponse:
        """Updates the status of a specific order."""

        # Convert the schema enum to the model enum
        model_new_status = ModelStatus(new_status.value)

        updated_order = await OrderRepository.update_order_status(db, order_id, model_new_status)

        if not updated_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_id} not found for update"
            )
        logger.info(f"Order {order_id} status updated to {new_status.value}")
        return OrderResponse.from_orm(updated_order)
