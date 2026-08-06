from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository

class UserService:

    def __init__(self,user_repository):
        self.user_repository = user_repository

    def register_user(self,db: Session,name: str,email: str,password: str,mobile: str):
        existing_user = self.user_repository.get_user_by_email(db,email)
        if existing_user:
            raise ValueError("Email is already registered")
        user = User(name=name,email=email,password=password,mobile=mobile)
        return self.user_repository.create_user(db, user)
    def login_user(self,db: Session,email: str,password: str):
        user = self.user_repository.get_user_by_email(db,email)
        if user is None or user.password != password:
            raise ValueError("Invalid email or password")
        return user
