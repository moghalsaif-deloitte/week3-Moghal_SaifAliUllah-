from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.models.category import Category
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductCreate


logger = get_logger(__name__)


class ProductService:

    def __init__(
        self,
        product_repository: ProductRepository,
    ):
        self.product_repository = product_repository

    def get_all_products(
        self,
        db: Session,
    ):
        try:
            return self.product_repository.get_all_products(
                db,
            )

        except SQLAlchemyError as exc:
            logger.exception(
                "Failed to retrieve all products",
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Products could not be retrieved",
            ) from exc

    def get_product_by_id(
        self,
        db: Session,
        product_id: int,
    ):
        if (
            isinstance(product_id, bool)
            or not isinstance(product_id, int)
            or product_id <= 0
        ):
            raise HTTPException(
                status_code=(
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                ),
                detail="Product ID must be a positive integer",
            )

        try:
            product = (
                self.product_repository.get_product_by_id(
                    db,
                    product_id,
                )
            )

            if product is None:
                logger.warning(
                    "Product not found | product_id=%s",
                    product_id,
                )

                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            return product

        except HTTPException:
            raise

        except SQLAlchemyError as exc:
            logger.exception(
                "Failed to retrieve product "
                "| product_id=%s",
                product_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Products could not be retrieved",
            ) from exc

        except Exception as exc:
            logger.exception(
                "Unexpected error retrieving product "
                "| product_id=%s",
                product_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Products could not be retrieved",
            ) from exc

    def search_products(
        self,
        db: Session,
        name: str | None = None,
        category_id: int | None = None,
    ):
        clean_name = None

        # Validate the product name.
        if name is not None:
            if not isinstance(name, str):
                raise HTTPException(
                    status_code=(
                        status.HTTP_422_UNPROCESSABLE_ENTITY
                    ),
                    detail=(
                        "Invalid product name or category ID"
                    ),
                )

            clean_name = name.strip()

            if not clean_name:
                raise HTTPException(
                    status_code=(
                        status.HTTP_422_UNPROCESSABLE_ENTITY
                    ),
                    detail=(
                        "Invalid product name or category ID"
                    ),
                )

        # Validate the category ID.
        if category_id is not None:
            if (
                isinstance(category_id, bool)
                or not isinstance(category_id, int)
                or category_id <= 0
            ):
                raise HTTPException(
                    status_code=(
                        status.HTTP_422_UNPROCESSABLE_ENTITY
                    ),
                    detail=(
                        "Invalid product name or category ID"
                    ),
                )

        try:
            # Check whether the category actually exists.
            if category_id is not None:
                category = (
                    db.query(Category)
                    .filter(
                        Category.category_id == category_id
                    )
                    .first()
                )

                if category is None:
                    logger.warning(
                        "Category not found during product search "
                        "| category_id=%s",
                        category_id,
                    )

                    raise HTTPException(
                        status_code=(
                            status.HTTP_404_NOT_FOUND
                        ),
                        detail="Category not found",
                    )

            products = (
                self.product_repository.search_products(
                    db=db,
                    name=clean_name,
                    category_id=category_id,
                )
            )

            products = products or []

            # According to your required behavior, a product
            # name that does not match any product is invalid
            # and must return 422 instead of 200 [].
            if clean_name is not None and not products:
                logger.warning(
                    "No product matched the supplied name "
                    "| name=%s",
                    clean_name,
                )

                raise HTTPException(
                    status_code=(
                        status.HTTP_422_UNPROCESSABLE_ENTITY
                    ),
                    detail=(
                        "Invalid product name or category ID"
                    ),
                )

            logger.info(
                "Product search completed "
                "| name=%s | category_id=%s "
                "| result_count=%s",
                clean_name,
                category_id,
                len(products),
            )

            return products

        except HTTPException:
            raise

        except SQLAlchemyError as exc:
            logger.exception(
                "Database error during product search "
                "| name=%s | category_id=%s",
                clean_name,
                category_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Products could not be retrieved",
            ) from exc

        except Exception as exc:
            logger.exception(
                "Unexpected error during product search "
                "| name=%s | category_id=%s",
                clean_name,
                category_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Products could not be retrieved",
            ) from exc

    def create_product(
        self,
        db: Session,
        product_data: ProductCreate,
    ):
        product_name = product_data.product_name.strip()

        if not product_name:
            raise HTTPException(
                status_code=(
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                ),
                detail="Product name cannot be empty",
            )

        try:
            category = (
                db.query(Category)
                .filter(
                    Category.category_id
                    == product_data.category_id
                )
                .first()
            )

            if category is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Category not found",
                )

            existing_product = (
                self.product_repository.get_by_name(
                    db,
                    product_name,
                )
            )

            if existing_product is not None:
                logger.warning(
                    "Product already exists "
                    "| product_name=%s",
                    product_name,
                )

                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Product name already exists",
                )

            product_values = product_data.model_dump()
            product_values["product_name"] = product_name

            product = (
                self.product_repository.create_product(
                    db,
                    product_values,
                )
            )

            logger.info(
                "Product created successfully "
                "| product_id=%s | product_name=%s",
                product.product_id,
                product_name,
            )

            return product

        except HTTPException:
            raise

        except IntegrityError as exc:
            db.rollback()

            logger.exception(
                "Product creation failed because of invalid "
                "category or product data "
                "| product_name=%s",
                product_name,
            )

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product could not be created",
            ) from exc

        except SQLAlchemyError as exc:
            db.rollback()

            logger.exception(
                "Database error while creating product "
                "| product_name=%s",
                product_name,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Product could not be created",
            ) from exc

        except Exception as exc:
            db.rollback()

            logger.exception(
                "Unexpected error while creating product "
                "| product_name=%s",
                product_name,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Product could not be created",
            ) from exc
