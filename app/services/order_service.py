from datetime import datetime
from decimal import Decimal

from app.models.order import Order, OrderDetail


class OrderService:

    def __init__(
        self,
        order_repository,
        cart_repository,
        product_repository
    ):
        self.order_repository = order_repository
        self.cart_repository = cart_repository
        self.product_repository = product_repository

    def checkout(self, db, user_id, payment_method):

        cart_items = self.cart_repository.get_cart_items(db, user_id)

        if not cart_items:
            raise ValueError("Cart is empty")

        total_amount = Decimal("0.00")
        checkout_items = []

        for cart_item in cart_items:

            if cart_item.quantity <= 0:
                raise ValueError("Cart quantity must be greater than zero")

            product = self.product_repository.get_product_by_id(
                db,
                cart_item.product_id
            )

            if product is None:
                raise ValueError(
                    f"Product {cart_item.product_id} does not exist"
                )

            if cart_item.quantity > product.available_quantity:
                raise ValueError(
                    f"Insufficient stock for product {product.product_name}"
                )

            product_price = Decimal(str(product.price))
            item_total = product_price * cart_item.quantity
            total_amount += item_total

            checkout_items.append(
                (cart_item, product, product_price)
            )

        order = Order(
            user_id=user_id,
            order_date=datetime.utcnow(),
            payment_method=payment_method,
            total_amount=total_amount
        )

        self.order_repository.create_order(db, order)
        db.flush()

        for cart_item, product, product_price in checkout_items:

            order_detail = OrderDetail(
                order_id=order.order_id,
                product_id=product.product_id,
                quantity=cart_item.quantity,
                price=product_price
            )

            self.order_repository.create_order_detail(
                db,
                order_detail
            )

            product.available_quantity -= cart_item.quantity

            self.product_repository.update_product(
                db,
                product
            )

            self.cart_repository.delete_cart_item(
                db,
                cart_item.cart_item_id
            )

        db.commit()
        db.refresh(order)

        return order

    def get_user_orders(self, db, user_id):

        return self.order_repository.get_orders_by_user(
            db,
            user_id
        )

    def get_orders(self, db, user_id):

        return self.get_user_orders(
            db,
            user_id
        )

    def get_order_details(self, db, order_id):

        order = self.order_repository.get_order_by_id(
            db,
            order_id
        )

        if order is None:
            raise ValueError("Order not found")

        return self.order_repository.get_order_details(
            db,
            order_id
        )
