from sqlalchemy.orm import Session

from app.repositories.product_repository import ProductRepository


class ProductService:

    def __init__(self, product_respository):
        self.product_repository = product_respository

    def get_all_products(self, db: Session):
        return self.product_repository.get_all_products(db)

    def get_product_by_id(self,db: Session,product_id: int):
        product = self.product_repository.get_product_by_id(db,product_id)
        if product is None:
            raise ValueError("Product not found")
        return product
    def search_products(self,db: Session,name: str = None,category_id: int = None
    ):
        return self.product_repository.search_products(db,name,category_id)
