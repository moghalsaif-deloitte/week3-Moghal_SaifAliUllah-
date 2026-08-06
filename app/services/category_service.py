from sqlalchemy.orm import Session

from app.repositories.category_repository import CategoryRepository


class CategoryService:

    def __init__(self,category_repository):
        self.category_repository = CategoryRepository

    def get_all_categories(self, db: Session):
        return self.category_repository.get_all_categories(db)

    def get_category_by_id(self,db: Session,category_id: int):
        category = self.category_repository.get_category_by_id(db,category_id)
        if category is None:
            raise ValueError("Category not found")
        return category
