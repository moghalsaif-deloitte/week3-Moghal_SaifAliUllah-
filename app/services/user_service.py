from fastapi import HTTPException
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserLogin


logger = get_logger(__name__)

password_hash = PasswordHash.recommended()


class UserService:

    def __init__(
        self,
        user_repository: UserRepository,
    ):
        self.user_repository = user_repository

    def register_user(
        self,
        db: Session,
        user_data: UserCreate,
    ):
        email = str(
            user_data.email
        ).strip().lower()

        logger.info(
            "User registration started email=%s",
            email,
        )

        existing_user = self.user_repository.get_by_email(
            db,
            email,
        )

        if existing_user:
            logger.warning(
                "User registration rejected because email already exists "
                "email=%s",
                email,
            )

            raise HTTPException(
                status_code=400,
                detail="Email is already registered",
            )

        # Never store the plain-text password.
        # Do not strip or modify the password.
        hashed_password = password_hash.hash(
            user_data.password
        )

        mobile = None

        if user_data.mobile:
            mobile = user_data.mobile.strip()

        try:
            user = self.user_repository.create(
                db=db,
                name=user_data.name.strip(),
                email=email,
                password=hashed_password,
                mobile=mobile,
            )

            logger.info(
                "User registered successfully "
                "user_id=%s email=%s",
                user.user_id,
                email,
            )

            return user

        except IntegrityError as exc:
            db.rollback()

            logger.exception(
                "User registration failed because of a database conflict "
                "email=%s",
                email,
            )

            raise HTTPException(
                status_code=400,
                detail="Email is already registered",
            ) from exc

    def login_user(
        self,
        db: Session,
        user_data: UserLogin,
    ):
        email = str(
            user_data.email
        ).strip().lower()

        logger.info(
            "User login started email=%s",
            email,
        )

        user = self.user_repository.get_by_email(
            db,
            email,
        )

        if user is None:
            logger.warning(
                "Login rejected because user was not found "
                "email=%s",
                email,
            )

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
            )

        try:
            password_is_valid = password_hash.verify(
                user_data.password,
                user.password,
            )

        except Exception:
            logger.warning(
                "Login rejected because stored password hash is invalid "
                "user_id=%s email=%s",
                user.user_id,
                email,
            )

            password_is_valid = False

        if not password_is_valid:
            logger.warning(
                "Login rejected because password is invalid "
                "user_id=%s email=%s",
                user.user_id,
                email,
            )

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
            )

        logger.info(
            "User login successful "
            "user_id=%s email=%s",
            user.user_id,
            email,
        )

        return user
