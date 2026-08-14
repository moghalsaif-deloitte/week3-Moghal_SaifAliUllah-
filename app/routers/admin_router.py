from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    status,
)

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.db.session import get_db
from app.dependencies import require_roles
from app.models.category import Category
from app.models.order import Order
from app.models.product import Product
from app.models.user import User
from app.schemas.admin_schema import (
    AdminCategoryCreate,
    AdminCategoryResponse,
    AdminCategoryUpdate,
    AdminProductCreate,
    AdminProductResponse,
    AdminProductUpdate,
)


logger = get_logger(__name__)


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"],
)


@router.post(
    "/products",
    response_model=AdminProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product",
    description=(
        "Allows an administrator to create a new product "
        "under an existing category."
    ),
    responses={
        400: {
            "description": "Invalid category or product data",
        },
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
    product_data: AdminProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    ),
):
    product_name = product_data.product_name.strip()

    logger.info(
        "Admin product creation started | "
        "admin_user_id=%s | product_name=%s",
        current_user.user_id,
        product_name,
    )

    if not product_name:
        logger.warning(
            "Product creation rejected because name is empty | "
            "admin_user_id=%s",
            current_user.user_id,
        )

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Product name cannot be empty",
        )

    existing_product = (
        db.query(Product)
        .filter(
            func.lower(Product.product_name)
            == product_name.lower()
        )
        .first()
    )

    if existing_product:
        logger.warning(
            "Product creation rejected because product already "
            "exists | admin_user_id=%s | product_name=%s",
            current_user.user_id,
            product_name,
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this name already exists",
        )

    product = Product(
        product_name=product_name,
        price=product_data.price,
        available_quantity=product_data.available_quantity,
        category_id=product_data.category_id,
    )

    try:
        db.add(product)
        db.commit()
        db.refresh(product)

        logger.info(
            "Product created successfully | "
            "admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product.product_id,
        )

        return product

    except IntegrityError as exc:
        db.rollback()

        logger.exception(
            "Product creation failed because of invalid data | "
            "admin_user_id=%s | product_name=%s",
            current_user.user_id,
            product_name,
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category or product data",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Database error while creating product | "
            "admin_user_id=%s",
            current_user.user_id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Product creation failed",
        ) from exc


@router.put(
    "/products/{product_id}",
    response_model=AdminProductResponse,
    summary="Update a product",
    description=(
        "Allows an administrator to update the name, price, "
        "available quantity, or category of a product."
    ),
    responses={
        400: {
            "description": "Invalid category or product data",
        },
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Admin access is required",
        },
        404: {
            "description": "Product not found",
        },
        409: {
            "description": (
                "A product with this name already exists"
            ),
        },
        422: {
            "description": "Invalid product update data",
        },
        500: {
            "description": "Product update failed",
        },
    },
)
def update_product(
    product_data: AdminProductUpdate,
    product_id: int = Path(
            gt=0,
            description="Positive product ID",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    ),
):
    logger.info(
        "Admin product update started | "
        "admin_user_id=%s | product_id=%s",
        current_user.user_id,
        product_id,
    )

    product = (
        db.query(Product)
        .filter(Product.product_id == product_id)
        .first()
    )

    if product is None:
        logger.warning(
            "Product update failed because product was not found | "
            "admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    if product_data.product_name is not None:
        product_name = product_data.product_name.strip()

        if not product_name:
            logger.warning(
                "Product update rejected because name is empty | "
                "admin_user_id=%s | product_id=%s",
                current_user.user_id,
                product_id,
            )

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Product name cannot be empty",
            )

        duplicate_product = (
            db.query(Product)
            .filter(
                func.lower(Product.product_name)
                == product_name.lower(),
                Product.product_id != product_id,
            )
            .first()
        )

        if duplicate_product:
            logger.warning(
                "Product update rejected because name already "
                "exists | admin_user_id=%s | product_id=%s",
                current_user.user_id,
                product_id,
            )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A product with this name already exists",
            )

        product.product_name = product_name

    if product_data.price is not None:
        product.price = product_data.price

    if product_data.available_quantity is not None:
        product.available_quantity = (
            product_data.available_quantity
        )

    if product_data.category_id is not None:
        product.category_id = product_data.category_id

    try:
        db.commit()
        db.refresh(product)

        logger.info(
            "Product updated successfully | "
            "admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        return product

    except IntegrityError as exc:
        db.rollback()

        logger.exception(
            "Product update failed because of invalid data | "
            "admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category or product data",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Database error while updating product | "
            "admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Product update failed",
        ) from exc


@router.delete(
    "/products/{product_id}",
    summary="Delete a product",
    description=(
        "Allows an administrator to delete a product. "
        "Deletion may fail if the product is referenced "
        "by an existing order."
    ),
    responses={
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Admin access is required",
        },
        404: {
            "description": "Product not found",
        },
        409: {
            "description": (
                "Product cannot be deleted because it is used "
                "by an existing order"
            ),
        },
        422: {
            "description": "Product ID must be positive",
        },
        500: {
            "description": "Product deletion failed",
        },
    },
)
def delete_product(
    product_id: int = Path(
            gt=0,
            description="Positive product ID",
        ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    ),
):
    logger.info(
        "Admin product deletion started | "
        "admin_user_id=%s | product_id=%s",
        current_user.user_id,
        product_id,
    )

    product = (
        db.query(Product)
        .filter(Product.product_id == product_id)
        .first()
    )

    if product is None:
        logger.warning(
            "Product deletion failed because product was not "
            "found | admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    try:
        db.delete(product)
        db.commit()

        logger.info(
            "Product deleted successfully | "
            "admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        return {
            "message": "Product deleted successfully",
            "product_id": product_id,
        }

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Product deletion failed because the product is "
            "in use | admin_user_id=%s | product_id=%s",
            current_user.user_id,
            product_id,
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product cannot be deleted because it is used "
                "by an existing order"
            ),
        ) from exc


# =========================================================
# CATEGORY ADMIN APIs
# =========================================================


@router.post(
    "/categories",
    response_model=AdminCategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a category",
    description=(
        "Allows an administrator to create a new product category."
    ),
    responses={
        400: {
            "description": "Invalid category data",
        },
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Admin access is required",
        },
        409: {
            "description": (
                "A category with this name already exists"
            ),
        },
        422: {
            "description": "Invalid category data",
        },
        500: {
            "description": "Category creation failed",
        },
    },
)
def create_category(
    category_data: AdminCategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    ),
):
    category_name = category_data.category_name.strip()

    logger.info(
        "Admin category creation started | "
        "admin_user_id=%s | category_name=%s",
        current_user.user_id,
        category_name,
    )

    if not category_name:
        logger.warning(
            "Category creation rejected because name is empty | "
            "admin_user_id=%s",
            current_user.user_id,
        )

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Category name cannot be empty",
        )

    existing_category = (
        db.query(Category)
        .filter(
            func.lower(Category.category_name)
            == category_name.lower()
        )
        .first()
    )

    if existing_category:
        logger.warning(
            "Category creation rejected because category already "
            "exists | admin_user_id=%s | category_name=%s",
            current_user.user_id,
            category_name,
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists",
        )

    category = Category(
        category_name=category_name,
    )

    try:
        db.add(category)
        db.commit()
        db.refresh(category)

        logger.info(
            "Category created successfully | "
            "admin_user_id=%s | category_id=%s",
            current_user.user_id,
            category.category_id,
        )

        return category

    except IntegrityError as exc:
        db.rollback()

        logger.exception(
            "Category creation failed | "
            "admin_user_id=%s | category_name=%s",
            current_user.user_id,
            category_name,
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category data",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Database error while creating category | "
            "admin_user_id=%s",
            current_user.user_id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Category creation failed",
        ) from exc


@router.put(
    "/categories/{category_id}",
    response_model=AdminCategoryResponse,
    summary="Update a category",
    description=(
        "Allows an administrator to rename an existing "
        "product category."
    ),
    responses={
        400: {
            "description": "Invalid category data",
        },
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Admin access is required",
        },
        404: {
            "description": "Category not found",
        },
        409: {
            "description": (
                "A category with this name already exists"
            ),
        },
        422: {
            "description": "Invalid category update data",
        },
        500: {
            "description": "Category update failed",
        },
    },
)
def update_category(
    category_data: AdminCategoryUpdate,
    category_id: int = Path(
            gt=0,
            description="Positive category ID",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    ),
):
    logger.info(
        "Admin category update started | "
        "admin_user_id=%s | category_id=%s",
        current_user.user_id,
        category_id,
    )

    category = (
        db.query(Category)
        .filter(Category.category_id == category_id)
        .first()
    )

    if category is None:
        logger.warning(
            "Category update failed because category was not "
            "found | admin_user_id=%s | category_id=%s",
            current_user.user_id,
            category_id,
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    if category_data.category_name is not None:
        category_name = category_data.category_name.strip()

        if not category_name:
            logger.warning(
                "Category update rejected because name is empty | "
                "admin_user_id=%s | category_id=%s",
                current_user.user_id,
                category_id,
            )

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Category name cannot be empty",
            )

        duplicate_category = (
            db.query(Category)
            .filter(
                func.lower(Category.category_name)
                == category_name.lower(),
                Category.category_id != category_id,
            )
            .first()
        )

        if duplicate_category:
            logger.warning(
                "Category update rejected because name already "
                "exists | admin_user_id=%s | category_id=%s",
                current_user.user_id,
                category_id,
            )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A category with this name already exists",
            )

        category.category_name = category_name

    try:
        db.commit()
        db.refresh(category)

        logger.info(
            "Category updated successfully | "
            "admin_user_id=%s | category_id=%s",
            current_user.user_id,
            category_id,
        )

        return category

    except IntegrityError as exc:
        db.rollback()

        logger.exception(
            "Category update failed | "
            "admin_user_id=%s | category_id=%s",
            current_user.user_id,
            category_id,
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category data",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Database error while updating category | "
            "admin_user_id=%s | category_id=%s",
            current_user.user_id,
            category_id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Category update failed",
        ) from exc


# =========================================================
# ADMIN ORDER API
# =========================================================


@router.get(
    "/orders",
    summary="View all orders",
    description=(
        "Allows an administrator to view a summary of all "
        "orders placed on the platform."
    ),
    responses={
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Admin access is required",
        },
        500: {
            "description": "Orders could not be retrieved",
        },
    },
)
def get_all_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    ),
):
    logger.info(
        "Admin order list request started | "
        "admin_user_id=%s",
        current_user.user_id,
    )

    try:
        orders = (
            db.query(Order)
            .order_by(Order.order_id.desc())
            .all()
        )

        logger.info(
            "Admin order list retrieved | "
            "admin_user_id=%s | order_count=%s",
            current_user.user_id,
            len(orders),
        )

        return [
            {
                "order_id": order.order_id,
                "user_id": order.user_id,
                "payment_method": order.payment_method,
                "total_amount": order.total_amount,
            }
            for order in orders
        ]

    except SQLAlchemyError as exc:
        logger.exception(
            "Admin order list retrieval failed | "
            "admin_user_id=%s",
            current_user.user_id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Orders could not be retrieved",
        ) from exc