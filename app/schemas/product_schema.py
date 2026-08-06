from pydantic import BaseModel, ConfigDict, Field


class Product(BaseModel):
    product_name: str
    description: str | None = None
    category_id: int
    price: float = Field(gt=0)
    available_quantity: int = Field(ge=0)
    product_url: str | None = None


class ProductCreate(BaseModel):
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

    model_config = ConfigDict(
        from_attributes=True
    )
