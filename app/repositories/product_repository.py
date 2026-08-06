from sqlalchemy.orm import Session

from app.models.product import Product

class ProductRepository:
    def get_all(self, db: Session):
        return db.query(Product).all()
    
    def get_by_id(self, db: Session, product_id: int):
        return db.query(Product).filter(Product.product_id == product_id).first()
    def search(self,db: Session,name: str | None = None,category_id: int | None = None):
        query = db.query(Product)
        if name:
            query = query.filter(Product.product_name.icontain(name))
        if category_id is not None:
            query = query.filter(Product.category_id == category_id)
        return query.all()
