from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user_model import User


class UserNotFoundError(Exception):
    """Raised when a requested user does not exist."""


class DuplicateEmailError(Exception):
    """Raised when an email is already assigned to another user."""


class UserService:
    def __init__(self, database: Session):
        self.database = database

    def list_users(self, role: Optional[str] = None, is_active: Optional[bool] = None) -> list[User]:
        statement = select(User).order_by(User.id)
        if role is not None:
            statement = statement.where(User.role == role)
        if is_active is not None:
            statement = statement.where(User.is_active == is_active)
        return list(self.database.scalars(statement).all())

    def get_user(self, user_id: int) -> User:
        user = self.database.get(User, user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def create_user(self, user_data: dict) -> User:
        if self.database.scalar(select(User).where(User.email == user_data["email"])):
            raise DuplicateEmailError(user_data["email"])

        new_user = User(**user_data)
        self.database.add(new_user)
        self.database.commit()
        self.database.refresh(new_user)
        return new_user

    def update_user(self, user_id: int, user_data: dict) -> User:
        user = self.get_user(user_id)
        email = user_data.get("email")
        if email and self.database.scalar(
            select(User).where(User.email == email, User.id != user_id)
        ):
            raise DuplicateEmailError(email)

        for field, value in user_data.items():
            setattr(user, field, value)
        self.database.commit()
        self.database.refresh(user)
        return user

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self.database.delete(user)
        self.database.commit()
