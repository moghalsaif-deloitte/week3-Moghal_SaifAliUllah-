from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.dependencies import require_roles
from app.dependencies import require_admin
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

@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_roles("admin"))
    ],
    summary="Create a product",
    description=(
        "Allows an administrator to create a new product. "
        "The product must reference an existing category."
    ),
    responses={
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Admin access is required",
        },
        409: {
            "description": (
                "A product with this name already exists"
            ),
        },
        422: {
            "description": "Invalid product data",
        },
        500: {
            "description": "Product creation failed",
        },
    },
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
):
    return product_service.create_product(
        db,
        product_data,
    )


@router.get(
    "/search",
    response_model=list[ProductResponse],
    summary="Search products",
    description=(
        "Searches active products by name and/or category. "
        "Both filters are optional."
    ),
    responses={
        422: {
            "description": (
                "The search name or category ID is invalid"
            ),
        },
        500: {
            "description": "Product search failed",
        },
    },
)
def search_products(
    name: str | None = Query(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional product name search text",
    ),
    category_id: int | None = Query(
        default=None,
        gt=0,
        description="Optional positive category ID",
    ),
    db: Session = Depends(get_db),
):
    return product_service.search_products(
        db,
        name,
        category_id,
    )


@router.get(
    "/",
    response_model=list[ProductResponse],
    summary="Browse products",
    description=(
        "Returns active products. Products can optionally "
        "be filtered by name or category."
    ),
    responses={
        422: {
            "description": (
                "The search name or category ID is invalid"
            ),
        },
        500: {
            "description": "Products could not be retrieved",
        },
    },
)
def get_products(
    name: str | None = Query(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional product name search text",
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
        "Returns the details of one active product "
        "using its product ID."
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
            "description": "Product could not be retrieved",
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
