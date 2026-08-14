from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CartAddRequest(BaseModel):
    product_id: int = Field(
        gt=0,
        description="Positive product ID",
    )

    quantity: int = Field(
        gt=0,
        description="Quantity must be greater than zero",
    )


class CartUpdateRequest(BaseModel):
    quantity: int = Field(
        gt=0,
        description="New quantity for the cart item",
    )


class CartItemResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    cart_item_id: int
    user_id: int
    product_id: int
    quantity: int


class CartSummaryResponse(BaseModel):
    total_items: int
    total_amount: Decimal


class CartClearResponse(BaseModel):
    message: str
    removed_items: int = Field(
        ge=0,
        description="Number of cart items removed",
    )
