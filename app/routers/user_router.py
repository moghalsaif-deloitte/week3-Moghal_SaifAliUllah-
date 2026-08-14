from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserLogin, UserResponse
from app.services.user_service import UserService
from app.schemas.user_schema import UserCreate, UserResponse

router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)


user_repository = UserRepository()
user_service = UserService(user_repository)

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description=(
        "Creates a new customer account. "
        "The password must contain at least 10 characters "
        "and is hashed before storage."
    ),
    responses={
        400: {
            "description": "Email is already registered",
        },
        409: {
            "description": "A user with this email already exists",
        },
        422: {
            "description": "Invalid registration data",
            "content": {
                "application/json": {
                    "examples": {
                        "short_password": {
                            "summary": "Password is too short",
                            "value": {
                                "detail": [
                                    {
                                        "type": "value_error",
                                        "loc": [
                                            "body",
                                            "password",
                                        ],
                                        "msg": (
                                            "Password must contain "
                                            "at least 10 characters"
                                        ),
                                        "input": "abc123",
                                    }
                                ]
                            },
                        }
                    }
                }
            },
        },
        500: {
            "description": (
                "Registration failed because of a server error"
            ),
        },
    },
)

def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    return user_service.register_user(
        db=db,
        user_data=user_data,
    )