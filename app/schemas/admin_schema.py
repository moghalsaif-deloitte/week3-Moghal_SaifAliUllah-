from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class AdminProductCreate(BaseModel):
    product_name: str = Field(
        min_length=2,
        max_length=255,
    )

    price: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    available_quantity: int = Field(
        ge=0,
    )

    category_id: int = Field(
        gt=0,
    )

    @field_validator("product_name")
    @classmethod
    def validate_product_name(
        cls,
        value: str,
    ) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "Product name cannot be empty"
            )

        return value


class AdminProductUpdate(BaseModel):
    product_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )

    price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    available_quantity: int | None = Field(
        default=None,
        ge=0,
    )

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator("product_name")
    @classmethod
    def validate_update_product_name(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError(
                "Product name cannot be empty"
            )

        return value

    @model_validator(mode="after")
    def validate_update_fields(self):
        if (
            self.product_name is None
            and self.price is None
            and self.available_quantity is None
            and self.category_id is None
        ):
            raise ValueError(
                "At least one product field must be provided"
            )

        return self


class AdminProductResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    product_id: int
    product_name: str
    price: Decimal
    available_quantity: int
    category_id: int
    is_active: bool


class AdminCategoryCreate(BaseModel):
    category_name: str = Field(
        min_length=2,
        max_length=255,
    )

    @field_validator("category_name")
    @classmethod
    def validate_category_name(
        cls,
        value: str,
    ) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "Category name cannot be empty"
            )

        return value


class AdminCategoryUpdate(BaseModel):
    category_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )

    @field_validator("category_name")
    @classmethod
    def validate_update_category_name(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError(
                "Category name cannot be empty"
            )

        return value

    @model_validator(mode="after")
    def validate_update_category_fields(self):
        if self.category_name is None:
            raise ValueError(
                "Category name must be provided"
            )

        return self


class AdminCategoryResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    category_id: int
    category_name: str
