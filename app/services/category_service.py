from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.category_repository import CategoryRepository
from app.schemas.category_schema import CategoryCreate


class CategoryService:

    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository

    def get_all_categories(self, db: Session):
        return self.category_repository.get_all_categories(db)

    def create_category(
        self,
        db: Session,
        category_data: CategoryCreate,
    ):
        category_name = category_data.category_name.strip()

        if not category_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category name cannot be empty",
            )

        existing_category = self.category_repository.get_by_name(
            db,
            category_name,
        )

        if existing_category is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category name already exists",
            )

        try:
            return self.category_repository.create_category(
                db,
                category_name,
            )
        except IntegrityError as exc:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category could not be created",
            ) from exc
