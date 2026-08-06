from fastapi import APIRouter, Depends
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
    order_repository,
    cart_repository,
    product_repository
)


@router.post("/checkout", response_model=OrderResponse)
def checkout(
    request: CheckoutRequest,
    db: Session = Depends(get_db)
):
    return order_service.checkout(
        db,
        request.user_id,
        request.payment_method
    )


@router.get("/details/{order_id}", response_model=OrderResponse)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db)
):
    return order_service.get_order_details(
        db,
        order_id
    )


@router.get("/{user_id}", response_model=list[OrderResponse])
def get_order_history(
    user_id: int,
    db: Session = Depends(get_db)
):
    return order_service.get_orders_by_user(
        db,
        user_id
    )
