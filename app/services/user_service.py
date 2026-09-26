from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.loan_model import Loan
from app.models.user_model import User


class UserNotFoundError(Exception):
    """Raised when a requested user does not exist."""


class DuplicateEmailError(Exception):
    """Raised when an email is already assigned to another user."""


class UserHasLoansError(Exception):
    """Raised when a user with loan history is deleted."""


class UserService:
    def __init__(self, database: Session):
        self.database = database

    def list_users(
        self,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        email: Optional[str] = None,
        order_by: str = "id",
        descending: bool = False,
    ) -> list[User]:
        order_column = {
            "id": User.id,
            "name": User.name,
            "created_at": User.created_at,
        }[order_by]
        statement = select(User).order_by(
            order_column.desc() if descending else order_column.asc()
        )
        if role is not None:
            statement = statement.where(User.role == role)
        if is_active is not None:
            statement = statement.where(User.is_active == is_active)
        if email is not None:
            statement = statement.where(User.email == email)
        return list(self.database.scalars(statement).all())

    def get_user(self, user_id: int) -> User:
        user = self.database.get(User, user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def get_user_by_email(self, email: str) -> User:
        user = self.database.scalar(select(User).where(User.email == email))
        if user is None:
            raise UserNotFoundError(email)
        return user

    def create_user(self, user_data: dict) -> User:
        user_data = dict(user_data)
        user_data.setdefault("hashed_password", "!password-reset-required!")
        if self.database.scalar(select(User).where(User.email == user_data["email"])):
            raise DuplicateEmailError(user_data["email"])

        new_user = User(**user_data)
        self.database.add(new_user)
        try:
            self.database.commit()
        except IntegrityError as error:
            self.database.rollback()
            raise DuplicateEmailError(user_data["email"]) from error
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
        try:
            self.database.commit()
        except IntegrityError as error:
            self.database.rollback()
            raise DuplicateEmailError(email) from error
        self.database.refresh(user)
        return user

    def replace_user(self, user_id: int, user_data: dict) -> User:
        return self.update_user(user_id, user_data)

    def patch_user(self, user_id: int, user_data: dict) -> User:
        return self.update_user(user_id, user_data)

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        if self.database.scalar(
            select(Loan.id).where(Loan.user_id == user_id).limit(1)
        ) is not None:
            raise UserHasLoansError(user_id)
        self.database.delete(user)
        self.database.commit()
