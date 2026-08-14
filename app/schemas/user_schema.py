from pydantic import (BaseModel, ConfigDict, EmailStr, Field, field_validator,)


class UserCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100,
        description="Name must contain between 2 and 100 characters"
    )

    email: EmailStr = Field(
        description="Enter a valid email address",
    )

    password: str = Field(
        min_length=8,
        max_length=100,
        description="Password must contain at least 8 characters"
    )

    mobile: str | None = Field(
        default=None,
        min_length=10,
        max_length=20,
        description="Mobile number must contain between 7 and 20 characters",
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "Name cannot be empty"
            )

        return value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("mobile")
    @classmethod
    def validate_mobile(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError(
                "Mobile number cannot be empty"
            )

        if not value.isdigit():
            raise ValueError(
                "Mobile number must contain only digits"
            )

        return value
    @field_validator("password", mode="before")
    @classmethod
    def validate_password(cls, value):
        if not isinstance(value, str):
            raise ValueError(
                "Password must be text"
            )

        if len(value) < 10:
            raise ValueError(
                "Password must contain at least 10 characters"
            )

        return value

class UserLogin(BaseModel):
    email: EmailStr = Field(
        description="Enter the registered email address",
    )

    password: str = Field(
        min_length=8,
        max_length=100,
        description="Password must contain at least 8 characters",
    )
    @field_validator("email")
    @classmethod
    def normalize_login_email(
        cls,
        value: EmailStr,
    ) -> str:
        return str(value).strip().lower()

class UserResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    user_id: int
    name: str
    email: EmailStr
    mobile: str | None = None
    role: str
