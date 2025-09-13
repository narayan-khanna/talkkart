import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime,
    Enum, Numeric, Index
)
from sqlalchemy.orm import relationship
from app.db.database import Base

# Define enum for order status
class OrderStatus(enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)  # foreign key from user service if integrated
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)

    total_amount = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to OrderItem
    items = relationship("OrderItem", back_populates="order", cascade="all, delete", passive_deletes=True)

    __table_args__ = (
        Index("idx_orders_user_status", "user_id", "status"),
    )

class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, nullable=False)  # in real world, FK to products table
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)  # snapshot of price at time of order

    order = relationship("Order", back_populates="items")

    __table_args__ = (
        Index("idx_order_items_order_product", "order_id", "product_id"),
    )
