from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductCreate, ProductResponse
from app.services.product_service import ProductService


router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)

product_repository = ProductRepository()
product_service = ProductService(product_repository)


@router.get(
    "/search",
    response_model=list[ProductResponse]
)
def search_products(
    name: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    db: Session = Depends(get_db)
):
    return product_service.search_products(
        db,
        name,
        category_id
    )


@router.get(
    "/",
    response_model=list[ProductResponse]
)
def get_all_products(
    db: Session = Depends(get_db)
):
    return product_service.get_all_products(db)


@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    return product_service.get_product_by_id(
        db,
        product_id
    )


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    return product_service.create_product(
        db,
        product_data
    )
