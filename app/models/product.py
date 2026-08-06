from sqlalchemy import CheckConstraint, Column, Float, Integer, String, Text

from app.db.base import Base


class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer,primary_key=True,index=True)
    product_name = Column(String(255),nullable=False,unique=True,index=True)
    description = Column(Text,nullable=True)
    category_id = Column(Integer,nullable=False,index=True)
    price = Column(Float,nullable=False)
    available_quantity = Column(Integer,nullable=False,default=0)
    product_url = Column(String(500),nullable=True)
