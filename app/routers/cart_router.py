from fastapi import (
    APIRouter,
    Depends,
    Path,
    status,
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.user import User
from app.schemas.cart_schema import (
    CartAddRequest,
    CartItemResponse,
    CartSummaryResponse,
    CartUpdateRequest,
)
from app.services.cart_service import CartService


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"],
)


cart_service = CartService()

@router.get(
    "/me",
    response_model=list[CartItemResponse],
    summary="View my cart",
    description=(
        "Returns the cart belonging to the authenticated user. "
        "The user ID is taken from the authentication token."
    ),
    responses={
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "The user does not have cart access",
        },
        500: {
            "description": "Cart could not be retrieved",
        },
    },
)
def get_my_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("customer", "admin")
    ),
):
    return cart_service.get_cart(
        db=db,
        user_id=current_user.user_id,
    )


@router.get(
    "/me/summary",
    response_model=CartSummaryResponse,
    summary="View my cart summary",
    description=(
        "Returns the total number of items and total value "
        "of the authenticated user's cart."
    ),
    responses={
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "The user does not have cart access",
        },
        500: {
            "description": "Cart summary could not be retrieved",
        },
    },
)
def get_my_cart_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("customer", "admin")
    ),
):
    return cart_service.get_cart_summary(
        db=db,
        user_id=current_user.user_id,
    )


@router.post(
    "/add",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a product to my cart",
    description=(
        "Adds a product and quantity to the authenticated "
        "customer's cart."
    ),
    responses={
        400: {
            "description": (
                "Product is unavailable or there is insufficient stock"
            ),
        },
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": "Only customers can add products to a cart",
        },
        404: {
            "description": "Product not found",
        },
        422: {
            "description": (
                "Product ID or quantity is invalid"
            ),
        },
        500: {
            "description": "Product could not be added to the cart",
        },
    },
)
def add_to_cart(
    request: CartAddRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("customer")
    ),
):
    return cart_service.add_to_cart(
        db=db,
        user_id=current_user.user_id,
        product_id=request.product_id,
        quantity=request.quantity,
    )


@router.put(
    "/update/{cart_item_id}",
    response_model=CartItemResponse,
    summary="Update a cart item",
    description=(
        "Updates the quantity of a cart item belonging to "
        "the authenticated customer."
    ),
    responses={
        400: {
            "description": "Requested quantity exceeds available stock",
        },
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": (
                "The cart item does not belong to the current user"
            ),
        },
        404: {
            "description": "Cart item not found",
        },
        422: {
            "description": (
                "Cart item ID or quantity is invalid"
            ),
        },
        500: {
            "description": "Cart item could not be updated",
        },
    },
)
def update_cart_item(
    cart_item_id: int = Path(
        ...,
        gt=0,
        description="Positive cart item ID",
    ),
    request: CartUpdateRequest = ...,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("customer")
    ),
):
    return cart_service.update_cart_item(
        db=db,
        cart_item_id=cart_item_id,
        quantity=request.quantity,
        user_id=current_user.user_id,
    )


@router.delete(
    "/remove/{cart_item_id}",
    summary="Remove an item from my cart",
    description=(
        "Removes a cart item belonging to the authenticated "
        "customer."
    ),
    responses={
        401: {
            "description": "Authentication is required",
        },
        403: {
            "description": (
                "The cart item does not belong to the current user"
            ),
        },
        404: {
            "description": "Cart item not found",
        },
        422: {
            "description": "Cart item ID is invalid",
        },
        500: {
            "description": "Cart item could not be removed",
        },
    },
)
def remove_cart_item(
    cart_item_id: int = Path(
        ...,
        gt=0,
        description="Positive cart item ID",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("customer")
    ),
):
    cart_service.remove_cart_item(
        db=db,
        cart_item_id=cart_item_id,
        user_id=current_user.user_id,
    )

    return {
        "message": "Cart item removed successfully",
    }
