from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductCreate


class ProductService:

    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    def get_all_products(self, db: Session):
        return self.product_repository.get_all_products(db)

    def get_product_by_id(self, db: Session, product_id: int):
        product = self.product_repository.get_product_by_id(
            db,
            product_id,
        )

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        return product

    def search_products(
        self,
        db: Session,
        name: str | None = None,
        category_id: int | None = None,
    ):
        return self.product_repository.search_products(
            db=db,
            name=name,
            category_id=category_id,
        )

    def create_product(
        self,
        db: Session,
        product_data: ProductCreate,
    ):
        existing_product = self.product_repository.get_by_name(
            db,
            product_data.product_name,
        )

        if existing_product is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product name already exists",
            )

        try:
            return self.product_repository.create_product(
                db,
                product_data.model_dump(),
            )

        except IntegrityError as exc:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product could not be created",
            ) from exc
