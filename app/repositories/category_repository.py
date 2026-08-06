from sqlalchemy.orm import Session

from app.models.category import Category


class CategoryRepository:

    def get_all_categories(self, db: Session):
        return db.query(Category).all()
