from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.order import Order
from app.models.product import Product
from app.schemas.admin_schema import (
    AdminCategoryCreateRequest,
    AdminCategoryUpdateRequest,
    AdminProductCreateRequest,
    AdminProductUpdateRequest,
)


class AdminService:



    def create_product(
        self,
        db: Session,
        product_data: AdminProductCreateRequest,
    ):
        product_name = product_data.product_name.strip()

        if not product_name:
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

        if existing_product is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A product with this name already exists",
            )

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

        product = Product(
            product_name=product_name,
            description=product_data.description,
            category_id=product_data.category_id,
            price=float(product_data.price),
            available_quantity=product_data.available_quantity,
            product_url=product_data.product_url,
            is_active=True,
        )

        try:
            db.add(product)
            db.commit()
            db.refresh(product)

            return product

        except Exception:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Product could not be created",
            )

    def update_product(
        self,
        db: Session,
        product_id: int,
        product_data: AdminProductUpdateRequest,
    ):
        product = (
            db.query(Product)
            .filter(
                Product.product_id == product_id
            )
            .first()
        )

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        if hasattr(product_data, "model_dump"):
            changes = product_data.model_dump(
                exclude_unset=True
            )
        else:
            changes = product_data.dict(
                exclude_unset=True
            )

        if not changes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field is required for update",
            )

        if "product_name" in changes:
            product_name = changes["product_name"].strip()

            if not product_name:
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

            if duplicate_product is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A product with this name already exists",
                )

            product.product_name = product_name

        if "description" in changes:
            product.description = changes["description"]

        if "category_id" in changes:
            category_id = changes["category_id"]

            if category_id is None:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Category ID cannot be null",
                )

            category = (
                db.query(Category)
                .filter(
                    Category.category_id == category_id
                )
                .first()
            )

            if category is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Category not found",
                )

            product.category_id = category_id

        if "price" in changes:
            product.price = float(changes["price"])

        if "available_quantity" in changes:
            product.available_quantity = (
                changes["available_quantity"]
            )

        if "product_url" in changes:
            product.product_url = changes["product_url"]

        try:
            db.commit()
            db.refresh(product)

            return product

        except Exception:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Product could not be updated",
            )

    def deactivate_product(
        self,
        db: Session,
        product_id: int,
    ):
        product = (
            db.query(Product)
            .filter(
                Product.product_id == product_id
            )
            .first()
        )

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product is already inactive",
            )

        try:
            product.is_active = False

            db.commit()
            db.refresh(product)

            return product

        except Exception:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Product could not be deactivated",
            )


    def create_category(
        self,
        db: Session,
        category_data: AdminCategoryCreateRequest,
    ):
        category_name = category_data.category_name.strip()

        if not category_name:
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

        if existing_category is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A category with this name already exists",
            )

        category = Category(
            category_name=category_name
        )

        try:
            db.add(category)
            db.commit()
            db.refresh(category)

            return category

        except Exception:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Category could not be created",
            )

    def update_category(
        self,
        db: Session,
        category_id: int,
        category_data: AdminCategoryUpdateRequest,
    ):
        category = (
            db.query(Category)
            .filter(
                Category.category_id == category_id
            )
            .first()
        )

        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        if hasattr(category_data, "model_dump"):
            changes = category_data.model_dump(
                exclude_unset=True
            )
        else:
            changes = category_data.dict(
                exclude_unset=True
            )

        if not changes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category name is required for update",
            )

        if "category_name" in changes:
            category_name = changes["category_name"].strip()

            if not category_name:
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

            if duplicate_category is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A category with this name already exists",
                )

            category.category_name = category_name

        try:
            db.commit()
            db.refresh(category)

            return category

        except Exception:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Category could not be updated",
            )



    def get_all_orders(
        self,
        db: Session,
    ):
        return (
            db.query(Order)
            .order_by(Order.order_date.desc())
            .all()
        )
