from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.cart_schema import (
    CartAddRequest,
    CartItemResponse,
    CartSummaryResponse,
    CartUpdateRequest
)
from app.services.cart_service import CartService


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)

cart_service = CartService()


@router.get(
    "/{user_id}/summary",
    response_model=CartSummaryResponse
)
def get_cart_summary(
    user_id: int,
    db: Session = Depends(get_db)
):
    return cart_service.get_cart_summary(
        db,
        user_id
    )


@router.get(
    "/{user_id}",
    response_model=list[CartItemResponse]
)
def get_cart(
    user_id: int,
    db: Session = Depends(get_db)
):
    return cart_service.get_cart(
        db,
        user_id
    )


@router.post(
    "/add",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED
)
def add_to_cart(
    request: CartAddRequest,
    db: Session = Depends(get_db)
):
    return cart_service.add_to_cart(
        db=db,
        user_id=request.user_id,
        product_id=request.product_id,
        quantity=request.quantity
    )


@router.put(
    "/update/{cart_item_id}",
    response_model=CartItemResponse
)
def update_cart_item(
    cart_item_id: int,
    request: CartUpdateRequest,
    db: Session = Depends(get_db)
):
    return cart_service.update_cart_item(
        db=db,
        cart_item_id=cart_item_id,
        quantity=request.quantity
    )


@router.delete("/remove/{cart_item_id}")
def remove_cart_item(
    cart_item_id: int,
    db: Session = Depends(get_db)
):
    cart_service.remove_cart_item(
        db=db,
        cart_item_id=cart_item_id
    )

    return {
        "message": "Cart item removed successfully"
    }
