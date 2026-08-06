from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.db.base import Base


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    order_date = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )
    payment_method = Column(String(50), nullable=False)
    total_amount = Column(
        Numeric(12, 2),
        nullable=False,
        default=0
    )

    order_details = relationship(
        "OrderDetail",
        back_populates="order",
        cascade="all, delete-orphan"
    )


class OrderDetail(Base):
    __tablename__ = "order_details"

    order_detail_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )
    product_id = Column(
        Integer,
        ForeignKey("products.product_id"),
        nullable=False
    )
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(12, 2), nullable=False)

    order = relationship(
        "Order",
        back_populates="order_details"
    )
