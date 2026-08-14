from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies import require_admin

from app.db.session import get_db
from app.repositories.category_repository import CategoryRepository
from app.schemas.category_schema import CategoryCreate, CategoryResponse
from app.services.category_service import CategoryService
from app.dependencies import require_roles

router = APIRouter(
    prefix="/api/categories",
    tags=["Categories"],
)

category_repository = CategoryRepository()
category_service = CategoryService(category_repository)


@router.get("/", response_model=list[CategoryResponse])
def get_all_categories(db: Session = Depends(get_db)):
    return category_service.get_all_categories(db)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_roles("admin"))
    ],
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
):
    return category_service.create_category(
        db,
        category_data,
    )
