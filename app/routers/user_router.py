from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserLogin, UserResponse
from app.services.user_service import UserService


router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)


user_repository = UserRepository()
user_service = UserService(user_repository)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    return user_service.register_user(
        db=db,
        user_data=user_data
    )


@router.post(
    "/login",
    response_model=UserResponse
)
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    return user_service.login_user(
        db=db,
        user_data=user_data
    )
