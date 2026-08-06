from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Text

from app.db.base import Base


class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True)
    product_name = Column(String, unique=True)
    description = Column(Text)
    category_id = Column(Integer,ForeignKey("categories.category_id"))
    price = Column(Numeric)
    available_quantity = Column(Integer)
    product_url = Column(String)