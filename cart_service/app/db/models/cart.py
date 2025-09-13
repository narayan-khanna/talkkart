from datetime import datetime
from sqlalchemy import Column, ForeignKey, String, Float, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from sqlalchemy.dialects.postgresql import UUID


class Cart(Base):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())

    items: Mapped[list["CartItem"]] = relationship(
        "CartItem", back_populates="cart", cascade="all, delete"
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(index=True)
    product_name: Mapped[str] = mapped_column()
    quantity: Mapped[int] = mapped_column(default=1)
    price: Mapped[float] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(default=func.now())

    cart: Mapped["Cart"] = relationship("Cart", back_populates="items")
