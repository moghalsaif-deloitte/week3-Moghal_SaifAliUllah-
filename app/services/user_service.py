from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserLogin


password_hash = PasswordHash.recommended()


class UserService:

    def __init__(
        self,
        user_repository: UserRepository
    ):
        self.user_repository = user_repository

    def register_user(
        self,
        db: Session,
        user_data: UserCreate
    ):
        email = str(user_data.email).strip().lower()

        existing_user = self.user_repository.get_by_email(
            db,
            email
        )

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email is already registered"
            )

        hashed_password = password_hash.hash(
            user_data.password
        )

        mobile = None

        if user_data.mobile:
            mobile = user_data.mobile.strip()

        try:
            return self.user_repository.create(
                db=db,
                name=user_data.name.strip(),
                email=email,
                password=hashed_password,
                mobile=mobile
            )

        except IntegrityError:
            db.rollback()

            raise HTTPException(
                status_code=400,
                detail="Email is already registered"
            )

    def login_user(
        self,
        db: Session,
        user_data: UserLogin
    ):
        email = str(user_data.email).strip().lower()

        user = self.user_repository.get_by_email(
            db,
            email
        )

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        password_is_valid = password_hash.verify(
            user_data.password,
            user.password
        )

        if not password_is_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        return user
