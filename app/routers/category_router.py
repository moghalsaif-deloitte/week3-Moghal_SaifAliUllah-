from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.category_repository import CategoryRepository
from app.schemas.category_schema import CategoryResponse
from app.services.category_service import CategoryService


router = APIRouter(
    prefix="/api/categories",
    tags=["Categories"]
)


category_repository = CategoryRepository()
category_service = CategoryService(category_repository)


@router.get("/", response_model=list[CategoryResponse])
def get_all_categories(
    db: Session = Depends(get_db)
):
    return category_service.get_all_categories(db)
