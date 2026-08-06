from sqlalchemy.orm import Session

from app.models.category import Category


class CategoryRepository:

    def get_all_categories(self, db: Session):
        return db.query(Category).order_by(Category.category_id).all()

    def get_by_name(self, db: Session, category_name: str):
        return (db.query(Category).filter(Category.category_name == category_name).first()
        )

    def create_category(self, db: Session, category_name: str):
        category = Category(category_name=category_name)

        db.add(category)
        db.commit()
        db.refresh(category)

        return category
