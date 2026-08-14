from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductResponse
from app.services.product_service import ProductService


router = APIRouter(
    prefix="/api/products",
    tags=["Products"],
)


product_repository = ProductRepository()
product_service = ProductService(
    product_repository,
)


@router.get(
    "/search",
    response_model=list[ProductResponse],
    summary="Search products",
    description=(
        "Returns products filtered by an optional product name "
        "and/or category ID. If no filters are provided, all "
        "available products are returned."
    ),
    responses={
        404: {
            "description": "Category not found",
        },
        422: {
            "description": (
                "Invalid product name or category ID"
            ),
        },
        500: {
            "description": (
                "Products could not be retrieved"
            ),
        },
    },
)
def search_products(
    name: str | None = Query(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional product name filter",
    ),
    category_id: int | None = Query(
        default=None,
        gt=0,
        description="Optional positive category ID",
    ),
    db: Session = Depends(get_db),
):
    return product_service.search_products(
        db=db,
        name=name,
        category_id=category_id,
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get product details",
    description=(
        "Returns the details of a product using its "
        "positive product ID."
    ),
    responses={
        404: {
            "description": "Product not found",
        },
        422: {
            "description": (
                "Product ID must be a positive integer"
            ),
        },
        500: {
            "description": (
                "Product could not be retrieved"
            ),
        },
    },
)
def get_product(
    product_id: int = Path(
        ...,
        gt=0,
        description="Positive product ID",
    ),
    db: Session = Depends(get_db),
):
    product = product_service.get_product_by_id(
        db,
        product_id,
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return product
