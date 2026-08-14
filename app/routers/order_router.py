from fastapi import (
    APIRouter,
    Depends,
    Path,
    status,
)
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.db.session import get_db
from app.dependencies import (
    get_current_user,
    require_roles,
)
from app.models.user import User
from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order_schema import (
    CheckoutRequest,
    OrderResponse,
)
from app.services.order_service import OrderService


logger = get_logger(__name__)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
)


order_repository = OrderRepository()
cart_repository = CartRepository()
product_repository = ProductRepository()


order_service = OrderService(
    order_repository=order_repository,
    cart_repository=cart_repository,
    product_repository=product_repository,
)


@router.post(
    "/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Checkout my cart",
    description=(
        "Creates an order from the authenticated customer's cart, "
        "updates product stock, and clears the cart after a "
        "successful checkout. The payment method must be cash, "
        "upi, or netbanking."
    ),
    responses={
        400: {
            "description": (
                "The cart is empty or there is insufficient stock."
            ),
        },
        401: {
            "description": "Authentication is required.",
        },
        403: {
            "description": "Only customers can checkout.",
        },
        404: {
            "description": (
                "A product in the cart could not be found."
            ),
        },
        422: {
            "description": (
                "Choose a valid payment method: "
                "cash, upi, or netbanking."
            ),
        },
        500: {
            "description": (
                "Checkout failed because of a server error."
            ),
        },
    },
)
def checkout(
    request: CheckoutRequest,
    current_user: User = Depends(
        require_roles("customer"),
    ),
    db: Session = Depends(get_db),
):
    payment_method = getattr(
        request.payment_method,
        "value",
        request.payment_method,
    )

    logger.info(
        "Checkout request received | user_id=%s",
        current_user.user_id,
    )

    return order_service.checkout(
        db=db,
        user_id=current_user.user_id,
        payment_method=payment_method,
    )


@router.get(
    "/me",
    response_model=list[OrderResponse],
    summary="View my order history",
    description=(
        "Returns the order history belonging to the "
        "authenticated user."
    ),
    responses={
        401: {
            "description": "Authentication is required.",
        },
        403: {
            "description": (
                "The user does not have permission to view orders."
            ),
        },
        500: {
            "description": (
                "Order history could not be retrieved."
            ),
        },
    },
)
def get_order_history(
    current_user: User = Depends(
        require_roles("customer", "admin"),
    ),
    db: Session = Depends(get_db),
):
    logger.info(
        "Order history requested | user_id=%s",
        current_user.user_id,
    )

    return order_service.get_orders_by_user(
        db=db,
        user_id=current_user.user_id,
    )


@router.get(
    "/details/{order_id}",
    response_model=OrderResponse,
    summary="View order details",
    description=(
        "Returns the details of an order belonging to "
        "the authenticated user."
    ),
    responses={
        401: {
            "description": "Authentication is required.",
        },
        404: {
            "description": (
                "The order was not found or does not belong "
                "to the authenticated user."
            ),
        },
        422: {
            "description": (
                "The order ID must be a positive integer."
            ),
        },
        500: {
            "description": (
                "Order details could not be retrieved."
            ),
        },
    },
)
def get_order_details(
    order_id: int = Path(
        ...,
        gt=0,
        description="Positive order ID",
    ),
    current_user: User = Depends(
        get_current_user,
    ),
    db: Session = Depends(get_db),
):
    logger.info(
        "Order details requested | order_id=%s | user_id=%s",
        order_id,
        current_user.user_id,
    )

    return order_service.get_order_details(
        db=db,
        order_id=order_id,
        user_id=current_user.user_id,
    )
