from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:

    def get_by_email(
        self,
        db: Session,
        email: str
    ):
        return (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

    def get_by_id(
        self,
        db: Session,
        user_id: int
    ):
        return (
            db.query(User)
            .filter(User.user_id == user_id)
            .first()
        )

    def create(
        self,
        db: Session,
        name: str,
        email: str,
        password: str,
        mobile: str | None
    ):
        new_user = User(
            name=name,
            email=email,
            password=password,
            mobile=mobile
        )

        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)

            return new_user

        except Exception:
            db.rollback()
            raise
