from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies import create_access_token
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import TokenResponse
from app.schemas.user_schema import UserLogin
from app.services.user_service import UserService


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)


user_repository = UserRepository()
user_service = UserService(user_repository)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in a user",
    description=(
        "Authenticates a user using their email and password "
        "and returns a JWT access token. "
        "Enter the user's email in the username field."
    ),
    responses={
        401: {
            "description": "Invalid email or password",
        },
        422: {
            "description": "Missing or invalid login fields",
        },
        500: {
            "description": "Login failed because of a server error",
        },
    },
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user_data = UserLogin(
        email=form_data.username,
        password=form_data.password,
    )

    user = user_service.login_user(
        db=db,
        user_data=user_data,
    )

    access_token = create_access_token(user)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )
