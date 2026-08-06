from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.cart import CartItem
from app.models.product import Product


class CartRepository:
    def get_cart_by_user(
        self,
        db: Session,
        user_id: int
    ):
        return (
            db.query(CartItem)
            .filter(CartItem.user_id == user_id)
            .all()
        )

    def get_by_id(
        self,
        db: Session,
        cart_item_id: int
    ):
        return (
            db.query(CartItem)
            .filter(CartItem.cart_item_id == cart_item_id)
            .first()
        )

    def get_by_user_and_product(
        self,
        db: Session,
        user_id: int,
        product_id: int
    ):
        return (
            db.query(CartItem)
            .filter(
                CartItem.user_id == user_id,
                CartItem.product_id == product_id
            )
            .first()
        )

    def create(
        self,
        db: Session,
        user_id: int,
        product_id: int,
        quantity: int
    ):
        cart_item = CartItem(
            user_id=user_id,
            product_id=product_id,
            quantity=quantity
        )

        db.add(cart_item)
        db.commit()
        db.refresh(cart_item)

        return cart_item

    def update_quantity(
        self,
        db: Session,
        cart_item: CartItem,
        quantity: int
    ):
        cart_item.quantity = quantity

        db.commit()
        db.refresh(cart_item)

        return cart_item

    def delete(
        self,
        db: Session,
        cart_item: CartItem
    ):
        db.delete(cart_item)
        db.commit()

    def get_cart_summary(
        self,
        db: Session,
        user_id: int
    ):
        cart_items = (
            db.query(CartItem.quantity, Product.price)
            .join(
                Product,
                Product.product_id == CartItem.product_id
            )
            .filter(CartItem.user_id == user_id)
            .all()
        )

        total_items = sum(
            quantity for quantity, price in cart_items
        )

        total_amount = sum(
            (
                Decimal(str(price)) * quantity
                for quantity, price in cart_items
            ),
            Decimal("0.00")
        )

        return {
            "total_items": total_items,
            "total_amount": total_amount
        }
