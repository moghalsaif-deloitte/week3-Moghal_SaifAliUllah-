from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    def get_all_products(self, db: Session):
        return db.query(Product).all()

    def get_product_by_id(
        self,
        db: Session,
        product_id: int
    ):
        return (
            db.query(Product)
            .filter(Product.product_id == product_id)
            .first()
        )

    def get_by_name(
        self,
        db: Session,
        product_name: str
    ):
        return (
            db.query(Product)
            .filter(Product.product_name == product_name)
            .first()
        )

    def search_products(
        self,
        db: Session,
        name: str | None = None,
        category_id: int | None = None
    ):
        query = db.query(Product)

        if name:
            query = query.filter(
                Product.product_name.ilike(f"%{name}%")
            )

        if category_id is not None:
            query = query.filter(
                Product.category_id == category_id
            )

        return query.all()

    def create_product(
        self,
        db: Session,
        product_data: dict
    ):
        product = Product(**product_data)

        db.add(product)
        db.commit()
        db.refresh(product)

        return product
