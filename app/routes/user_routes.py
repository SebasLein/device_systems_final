from typing import Annotated, List, Optional

from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from app.dependencies.user_dependencies import ApiHeadersDependency, UserServiceDependency
from app.schemas.user_schema import UserCreate, UserReplace, UserResponse, UserRole, UserUpdate
from app.services.user_service import DuplicateEmailError, UserNotFoundError

router = APIRouter(prefix="/users", tags=["Users"])
UserId = Annotated[int, Path(..., ge=1, description="ID del usuario")]


def raise_http_error(error: Exception) -> None:
    if isinstance(error, UserNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {error.args[0]} no encontrado",
        )
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="El correo electrónico ya se encuentra registrado.",
    )


@router.get("", response_model=List[UserResponse], summary="Listar usuarios")
def get_users(
    _headers: ApiHeadersDependency,
    user_service: UserServiceDependency,
    role: Optional[UserRole] = Query(None, description="Filtrar por rol"),
    is_active: Optional[bool] = Query(None, description="Filtrar por estado"),
):
    return user_service.list_users(role=role.value if role else None, is_active=is_active)


@router.get("/{user_id}", response_model=UserResponse, summary="Consultar un usuario")
def get_user_by_id(_headers: ApiHeadersDependency, user_service: UserServiceDependency, user_id: UserId):
    try:
        return user_service.get_user(user_id)
    except UserNotFoundError as error:
        raise_http_error(error)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un usuario",
)
def create_user(
    _headers: ApiHeadersDependency,
    user_service: UserServiceDependency,
    user_data: UserCreate,
    response: Response,
):
    try:
        created_user = user_service.create_user(user_data.model_dump(mode="json"))
        response.headers["Location"] = f"/users/{created_user['id']}"
        return created_user
    except DuplicateEmailError as error:
        raise_http_error(error)


@router.put("/{user_id}", response_model=UserResponse, summary="Reemplazar un usuario")
def replace_user(
    _headers: ApiHeadersDependency,
    user_service: UserServiceDependency,
    user_id: UserId,
    user_data: UserReplace,
):
    try:
        return user_service.update_user(user_id, user_data.model_dump(mode="json"))
    except (UserNotFoundError, DuplicateEmailError) as error:
        raise_http_error(error)


@router.patch("/{user_id}", response_model=UserResponse, summary="Actualizar parcialmente un usuario")
def update_user(
    _headers: ApiHeadersDependency,
    user_service: UserServiceDependency,
    user_id: UserId,
    user_data: UserUpdate,
):
    update_data = user_data.model_dump(exclude_unset=True, mode="json")
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe enviar al menos un campo para actualizar.",
        )

    try:
        return user_service.update_user(user_id, update_data)
    except (UserNotFoundError, DuplicateEmailError) as error:
        raise_http_error(error)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar un usuario")
def delete_user(
    _headers: ApiHeadersDependency,
    user_service: UserServiceDependency,
    user_id: UserId,
):
    try:
        user_service.delete_user(user_id)
    except UserNotFoundError as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
