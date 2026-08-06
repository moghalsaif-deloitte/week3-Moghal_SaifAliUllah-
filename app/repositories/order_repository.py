from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.order import Order, OrderDetail


class OrderRepository:

    def create_order(self,db: Session,user_id: int,payment_method: str,total_amount: Decimal):
        order = Order(user_id=user_id,payment_method=payment_method,total_amount=total_amount)
        db.add(order)
        db.flush()
        db.refresh(order)
        return order
    def create_order_detail(self,db: Session,order_id: int,product_id: int,quantity: int,price: Decimal):
        order_detail = OrderDetail(order_id=order_id,product_id=product_id,quantity=quantity,price=price)
        db.add(order_detail)
        db.flush()
        db.refresh(order_detail)
        return order_detail
    def get_orders_by_user(self,db: Session,user_id: int):
        return (db.query(Order).filter(Order.user_id == user_id).all())

    def get_order_by_id(self,db: Session,order_id: int):
        return (db.query(Order).filter(Order.order_id == order_id).first())
    def get_order_details(self,db: Session,order_id: int):
        return (db.query(OrderDetail).filter(OrderDetail.order_id == order_id).all())
