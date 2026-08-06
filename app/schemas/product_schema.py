from pydantic import BaseModel, ConfigDict


class Product(BaseModel):
    product_name: str
    description: str | None = None
    category_id: int
    price: float
    available_quantity: int
    product_url: str | None = None


class ProductDescription(BaseModel):
    description: str


class ProductResponse(BaseModel):
    product_id: int
    product_name: str
    description: str | None = None
    category_id: int
    price: float
    available_quantity: int
    product_url: str | None = None

    model_config = ConfigDict(from_attributes=True)
