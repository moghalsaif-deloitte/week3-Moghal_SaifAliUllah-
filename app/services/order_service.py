from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository


class OrderService:

    def __init__(
        self,
        order_repository: OrderRepository,
        cart_repository: CartRepository,
        product_repository: ProductRepository
    ):
        self.order_repository = order_repository
        self.cart_repository = cart_repository
        self.product_repository = product_repository

    def checkout(
        self,
        db: Session,
        user_id: int,
        payment_method: str
    ):
        cart_items = self.cart_repository.get_cart_by_user(
            db,
            user_id
        )

        if not cart_items:
            raise HTTPException(
                status_code=400,
                detail="Cart is empty"
            )

        total_amount = Decimal("0.00")
        checkout_items = []

        try:
            for cart_item in cart_items:
                if cart_item.quantity <= 0:
                    raise HTTPException(
                        status_code=400,
                        detail="Cart quantity must be greater than zero"
                    )

                product = self.product_repository.get_product_by_id(
                    db,
                    cart_item.product_id
                )

                if product is None:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Product {cart_item.product_id} not found"
                    )

                if cart_item.quantity > product.available_quantity:
                    raise HTTPException(
                        status_code=400,
                        detail=(
                            f"Insufficient stock for "
                            f"{product.product_name}"
                        )
                    )

                product_price = Decimal(str(product.price))
                item_total = product_price * cart_item.quantity
                total_amount += item_total

                checkout_items.append(
                    (
                        cart_item,
                        product,
                        product_price
                    )
                )

            clean_payment_method = payment_method.strip()

            if not clean_payment_method:
                raise HTTPException(
                    status_code=400,
                    detail="Payment method is required"
                )

            order = self.order_repository.create_order(
                db=db,
                user_id=user_id,
                payment_method=clean_payment_method,
                total_amount=total_amount
            )

            for cart_item, product, product_price in checkout_items:
                self.order_repository.create_order_detail(
                    db=db,
                    order_id=order.order_id,
                    product_id=product.product_id,
                    quantity=cart_item.quantity,
                    price=product_price
                )

                product.available_quantity -= cart_item.quantity

                db.delete(cart_item)

            db.commit()

            saved_order = self.order_repository.get_order_by_id(
                db,
                order.order_id
            )

            if saved_order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order could not be retrieved"
                )

            return saved_order

        except HTTPException:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Checkout failed"
            )

    def get_orders_by_user(
        self,
        db: Session,
        user_id: int
    ):
        return self.order_repository.get_orders_by_user(
            db,
            user_id
        )

    def get_order_details(
        self,
        db: Session,
        order_id: int
    ):
        order = self.order_repository.get_order_by_id(
            db,
            order_id
        )

        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        return order
