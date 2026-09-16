from typing import Annotated

from fastapi import Depends

from app.services.user_service import UserService


def get_user_service() -> UserService:
    return UserService()


UserServiceDependency = Annotated[UserService, Depends(get_user_service)]
