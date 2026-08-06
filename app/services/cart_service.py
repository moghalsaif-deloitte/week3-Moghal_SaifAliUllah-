from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository


class CartService:
    def __init__(self):
        self.cart_repository = CartRepository()
        self.product_repository = ProductRepository()

    def get_cart(
        self,
        db: Session,
        user_id: int
    ):
        return self.cart_repository.get_cart_by_user(
            db,
            user_id
        )

    def add_to_cart(
        self,
        db: Session,
        user_id: int,
        product_id: int,
        quantity: int
    ):
        if quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Quantity must be greater than zero"
            )

        product = self.product_repository.get_product_by_id(
            db,
            product_id
        )

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        existing_item = (
            self.cart_repository.get_by_user_and_product(
                db,
                user_id,
                product_id
            )
        )

        total_quantity = quantity

        if existing_item is not None:
            total_quantity = existing_item.quantity + quantity

        if total_quantity > product.available_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Requested quantity exceeds available stock"
            )

        if existing_item is not None:
            return self.cart_repository.update_quantity(
                db,
                existing_item,
                total_quantity
            )

        return self.cart_repository.create(
            db,
            user_id,
            product_id,
            quantity
        )

    def update_cart_item(
        self,
        db: Session,
        cart_item_id: int,
        quantity: int
    ):
        if quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Quantity must be greater than zero"
            )

        cart_item = self.cart_repository.get_by_id(
            db,
            cart_item_id
        )

        if cart_item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cart item not found"
            )

        product = self.product_repository.get_product_by_id(
            db,
            cart_item.product_id
        )

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        if quantity > product.available_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Requested quantity exceeds available stock"
            )

        return self.cart_repository.update_quantity(
            db,
            cart_item,
            quantity
        )

    def remove_cart_item(
        self,
        db: Session,
        cart_item_id: int
    ):
        cart_item = self.cart_repository.get_by_id(
            db,
            cart_item_id
        )

        if cart_item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cart item not found"
            )

        self.cart_repository.delete(
            db,
            cart_item
        )

    def get_cart_summary(
        self,
        db: Session,
        user_id: int
    ):
        return self.cart_repository.get_cart_summary(
            db,
            user_id
        )
