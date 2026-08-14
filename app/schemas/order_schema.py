from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CheckoutRequest(BaseModel):
    payment_method: str = Field(
        min_length=1,
        max_length=50,
    )


class OrderDetailResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    order_detail_id: int
    order_id: int
    product_id: int
    quantity: int
    price: Decimal


class OrderResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    order_id: int
    user_id: int
    order_date: datetime
    payment_method: str
    total_amount: Decimal
    order_details: list[OrderDetailResponse] = Field(
        default_factory=list,
    )
