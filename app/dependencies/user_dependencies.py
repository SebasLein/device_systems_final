from typing import Annotated

from fastapi import Depends

from app.services.user_service import UserService


def get_user_service() -> UserService:
    return UserService()


from fastapi import Depends, Response
UserServiceDependency = Annotated[UserService, Depends(get_user_service)]


def set_api_headers(response: Response) -> None:
    response.headers["X-App-Name"] = "device_systems"
    response.headers["X-API-Version"] = "2.0"


ApiHeadersDependency = Annotated[None, Depends(set_api_headers)]
