from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String

from app.db.base import Base


class Order(Base):
    __tablename__ = "orders"
    order_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    order_date = Column(DateTime)
    payment_method = Column(String)
    total_amount = Column(Numeric)

class OrderDetail(Base):
    __tablename__ = "order_details"
    order_detail_id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity = Column(Integer)
    price = Column(Numeric)