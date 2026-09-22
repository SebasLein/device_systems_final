from typing import Annotated

from fastapi import Depends, HTTPException, Path, status
from app.dependencies.database_dependency import DatabaseDependency
from app.models.user_model import User

from app.services.user_service import UserNotFoundError, UserService


def get_user_service(database: DatabaseDependency) -> UserService:
    return UserService(database)


UserServiceDependency = Annotated[UserService, Depends(get_user_service)]

def get_user_or_404(
    user_id: int = Path(..., ge=1, description="ID del usuario"),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return user_service.get_user(user_id)
    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        ) from error


UserByIdDependency = Annotated[User, Depends(get_user_or_404)]


from fastapi import Response


def set_api_headers(response: Response) -> None:
    response.headers["X-App-Name"] = "device_systems"
    response.headers["X-API-Version"] = "2.0"


ApiHeadersDependency = Annotated[None, Depends(set_api_headers)]
