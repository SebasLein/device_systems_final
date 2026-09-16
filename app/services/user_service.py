from typing import List, Optional

from app.data.users_db import UserRecord, users_db


class UserNotFoundError(Exception):
    """Raised when a requested user does not exist."""


class DuplicateEmailError(Exception):
    """Raised when an email is already assigned to another user."""


class UserService:
    def __init__(self, database: Optional[List[UserRecord]] = None):
        self.database = users_db if database is None else database

    def list_users(self, role: Optional[str] = None, is_active: Optional[bool] = None) -> List[UserRecord]:
        return [
            user for user in self.database
            if (role is None or user["role"] == role)
            and (is_active is None or user["is_active"] == is_active)
        ]

    def get_user(self, user_id: int) -> UserRecord:
        user = next((user for user in self.database if user["id"] == user_id), None)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def create_user(self, user_data: dict) -> UserRecord:
        if any(user["email"] == user_data["email"] for user in self.database):
            raise DuplicateEmailError(user_data["email"])

        new_user: UserRecord = {
            "id": max((int(user["id"]) for user in self.database), default=0) + 1,
            **user_data,
        }
        self.database.append(new_user)
        return new_user

    def update_user(self, user_id: int, user_data: dict) -> UserRecord:
        user = self.get_user(user_id)
        email = user_data.get("email")
        if email and any(
            other["id"] != user_id and other["email"] == email
            for other in self.database
        ):
            raise DuplicateEmailError(email)

        user.update(user_data)
        return user

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self.database.remove(user)
