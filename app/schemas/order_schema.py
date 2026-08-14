from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class PaymentMethod(str, Enum):
    CASH = "cash"
    UPI = "upi"
    NETBANKING = "netbanking"


PAYMENT_METHOD_ERROR = (
    "Choose a valid payment method: "
    "cash, upi, or netbanking"
)


class CheckoutRequest(BaseModel):
    payment_method: PaymentMethod = Field(
        description=(
            "Choose one payment method: "
            "cash, upi, or netbanking"
        ),
        examples=["cash"],
    )

    @field_validator(
        "payment_method",
        mode="before",
    )
    @classmethod
    def validate_payment_method(
        cls,
        value,
    ):
        if not isinstance(value, str):
            raise ValueError(
                PAYMENT_METHOD_ERROR
            )

        clean_value = value.strip().lower()

        allowed_methods = {
            PaymentMethod.CASH.value,
            PaymentMethod.UPI.value,
            PaymentMethod.NETBANKING.value,
        }

        if clean_value not in allowed_methods:
            raise ValueError(
                PAYMENT_METHOD_ERROR
            )

        return clean_value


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
