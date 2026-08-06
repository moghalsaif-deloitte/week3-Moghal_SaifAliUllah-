from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CartAddRequest(BaseModel):
    user_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class CartUpdateRequest(BaseModel):
    quantity: int = Field(gt=0)


class CartItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    cart_item_id: int
    user_id: int
    product_id: int
    quantity: int


class CartSummaryResponse(BaseModel):
    total_items: int
    total_amount: Decimal