from sqlalchemy import Column, ForeignKey, Integer

from app.db.base import Base


class CartItem(Base):
    __tablename__ = "cart_items"

    cart_item_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False,
        index=True
    )

    product_id = Column(
        Integer,
        ForeignKey("products.product_id"),
        nullable=False,
        index=True
    )

    quantity = Column(
        Integer,
        nullable=False
    )
