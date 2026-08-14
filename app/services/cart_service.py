from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository


logger = get_logger(__name__)


class CartService:

    def __init__(
        self,
        cart_repository: CartRepository | None = None,
        product_repository: ProductRepository | None = None,
    ):
        self.cart_repository = (
            cart_repository or CartRepository()
        )

        self.product_repository = (
            product_repository or ProductRepository()
        )

    def get_cart(
        self,
        db: Session,
        user_id: int,
    ):
        try:
            return self.cart_repository.get_cart_by_user(
                db=db,
                user_id=user_id,
            )

        except SQLAlchemyError as exc:
            logger.exception(
                "Failed to retrieve cart | user_id=%s",
                user_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Cart could not be retrieved",
            ) from exc

    def get_cart_summary(
        self,
        db: Session,
        user_id: int,
    ):
        try:
            summary = (
                self.cart_repository.get_cart_summary(
                    db=db,
                    user_id=user_id,
                )
            )

            return {
                "total_items": summary["total_items"],
                "total_amount": Decimal(
                    str(summary["total_amount"])
                ),
            }

        except SQLAlchemyError as exc:
            logger.exception(
                "Failed to retrieve cart summary "
                "| user_id=%s",
                user_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Cart summary could not be retrieved",
            ) from exc

    def add_to_cart(
        self,
        db: Session,
        user_id: int,
        product_id: int,
        quantity: int,
    ):
        if product_id <= 0:
            raise HTTPException(
                status_code=(
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                ),
                detail="Product ID must be greater than zero",
            )

        if quantity <= 0:
            raise HTTPException(
                status_code=(
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                ),
                detail="Quantity must be greater than zero",
            )

        try:
            product = (
                self.product_repository.get_product_by_id(
                    db=db,
                    product_id=product_id,
                )
            )

            if product is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            if (
                hasattr(product, "is_active")
                and not product.is_active
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Product is inactive",
                )

            existing_item = (
                self.cart_repository.get_by_user_and_product(
                    db=db,
                    user_id=user_id,
                    product_id=product_id,
                )
            )

            total_quantity = quantity

            if existing_item is not None:
                total_quantity = (
                    existing_item.quantity + quantity
                )

            if (
                total_quantity
                > product.available_quantity
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        "Requested quantity exceeds "
                        "available stock"
                    ),
                )

            if existing_item is not None:
                cart_item = (
                    self.cart_repository.update_quantity(
                        db=db,
                        cart_item=existing_item,
                        quantity=total_quantity,
                    )
                )

            else:
                cart_item = self.cart_repository.create(
                    db=db,
                    user_id=user_id,
                    product_id=product_id,
                    quantity=quantity,
                )

            logger.info(
                "Product added to cart | user_id=%s "
                "| product_id=%s | quantity=%s",
                user_id,
                product_id,
                total_quantity,
            )

            return cart_item

        except HTTPException:
            raise

        except IntegrityError as exc:
            db.rollback()

            logger.exception(
                "Cart insert/update failed | user_id=%s "
                "| product_id=%s",
                user_id,
                product_id,
            )

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product could not be added to the cart",
            ) from exc

        except SQLAlchemyError as exc:
            db.rollback()

            logger.exception(
                "Database error while adding product to cart "
                "| user_id=%s | product_id=%s",
                user_id,
                product_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Product could not be added to the cart",
            ) from exc

    def update_cart_item(
        self,
        db: Session,
        cart_item_id: int,
        quantity: int,
        user_id: int,
    ):
        if cart_item_id <= 0:
            raise HTTPException(
                status_code=(
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                ),
                detail=(
                    "Cart item ID must be greater than zero"
                ),
            )

        if quantity <= 0:
            raise HTTPException(
                status_code=(
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                ),
                detail="Quantity must be greater than zero",
            )

        try:
            cart_item = self.cart_repository.get_by_id(
                db=db,
                cart_item_id=cart_item_id,
            )

            if (
                cart_item is None
                or cart_item.user_id != user_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Cart item not found",
                )

            product = (
                self.product_repository.get_product_by_id(
                    db=db,
                    product_id=cart_item.product_id,
                )
            )

            if product is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            if (
                hasattr(product, "is_active")
                and not product.is_active
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Product is inactive",
                )

            if (
                quantity
                > product.available_quantity
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        "Requested quantity exceeds "
                        "available stock"
                    ),
                )

            updated_item = (
                self.cart_repository.update_quantity(
                    db=db,
                    cart_item=cart_item,
                    quantity=quantity,
                )
            )

            logger.info(
                "Cart item quantity updated | user_id=%s "
                "| cart_item_id=%s | quantity=%s",
                user_id,
                cart_item_id,
                quantity,
            )

            return updated_item

        except HTTPException:
            raise

        except SQLAlchemyError as exc:
            db.rollback()

            logger.exception(
                "Failed to update cart item | user_id=%s "
                "| cart_item_id=%s",
                user_id,
                cart_item_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Cart item could not be updated",
            ) from exc

    def clear_cart(
        self,
        db: Session,
        user_id: int,
    ):
        try:
            cart_items = (
                self.cart_repository.get_cart_by_user(
                    db=db,
                    user_id=user_id,
                )
                or []
            )

            removed_items = len(cart_items)

            for cart_item in cart_items:
                db.delete(cart_item)

            db.commit()

            logger.info(
                "Cart cleared successfully | user_id=%s "
                "| removed_items=%s",
                user_id,
                removed_items,
            )

            return {
                "message": "Cart cleared successfully",
                "removed_items": removed_items,
            }

        except SQLAlchemyError as exc:
            db.rollback()

            logger.exception(
                "Failed to clear cart | user_id=%s",
                user_id,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail="Cart could not be cleared",
            ) from exc
