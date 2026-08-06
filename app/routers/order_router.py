from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order_schema import CheckoutRequest, OrderResponse
from app.services.order_service import OrderService


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


order_repository = OrderRepository()
cart_repository = CartRepository()
product_repository = ProductRepository()

order_service = OrderService(
    order_repository=order_repository,
    cart_repository=cart_repository,
    product_repository=product_repository
)


@router.post(
    "/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def checkout(
    request: CheckoutRequest,
    db: Session = Depends(get_db)
):
    return order_service.checkout(
        db=db,
        user_id=request.user_id,
        payment_method=request.payment_method
    )


@router.get(
    "/details/{order_id}",
    response_model=OrderResponse
)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db)
):
    return order_service.get_order_details(
        db=db,
        order_id=order_id
    )


@router.get(
    "/user/{user_id}",
    response_model=list[OrderResponse]
)
def get_order_history(
    user_id: int,
    db: Session = Depends(get_db)
):
    return order_service.get_orders_by_user(
        db=db,
        user_id=user_id
    )
