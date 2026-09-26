from typing import Annotated, List, Literal, Optional

from fastapi import APIRouter, HTTPException, Path, Query, Request, Response, status

from app.auth.rate_limiter import limiter
from app.dependencies.auth_dependency import AdminUserDependency, CurrentActiveUserDependency
from app.dependencies.user_dependencies import (
    ApiHeadersDependency,
    UserByIdDependency,
    UserServiceDependency,
)
from app.schemas.user_schema import UserCreate, UserPatch, UserResponse, UserRole, UserUpdate
from app.services.user_service import DuplicateEmailError, UserHasLoansError, UserNotFoundError

router = APIRouter(prefix="/users", tags=["Users"])
UserId = Annotated[int, Path(..., ge=1, description="ID del usuario")]


def raise_http_error(error: Exception) -> None:
    if isinstance(error, UserNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
    if isinstance(error, UserHasLoansError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar un usuario con historial de préstamos.",
        )
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El correo electrónico ya se encuentra registrado.",
    )


@router.get(
    "",
    response_model=List[UserResponse],
    summary="Listar usuarios",
    description="Obtiene todos los usuarios y permite filtrarlos por rol o estado.",
    response_description="Lista de usuarios registrados.",
    responses={422: {"description": "Parámetros de consulta inválidos."}},
)
@limiter.limit("30/minute")
def get_users(
    request: Request,
    _headers: ApiHeadersDependency,
    _current_user: CurrentActiveUserDependency,
    user_service: UserServiceDependency,
    role: Optional[UserRole] = Query(None, description="Filtrar por rol"),
    is_active: Optional[bool] = Query(None, description="Filtrar por estado"),
    email: Optional[str] = Query(None, description="Buscar por correo electrónico"),
    order_by: Literal["id", "name", "created_at"] = Query(
        "id", description="Campo de ordenamiento"
    ),
    descending: bool = Query(False, description="Orden descendente"),
):
    return user_service.list_users(
        role=role.value if role else None,
        is_active=is_active,
        email=email,
        order_by=order_by,
        descending=descending,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Consultar un usuario",
    description="Obtiene un usuario existente mediante su identificador.",
    response_description="Datos del usuario consultado.",
    responses={404: {"description": "Usuario no encontrado."}, 409: {"description": "Tiene historial de préstamos."}, 422: {"description": "ID inválido."}},
)
def get_user_by_id(
    _headers: ApiHeadersDependency,
    _current_user: CurrentActiveUserDependency,
    user: UserByIdDependency,
):
    return user


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un usuario",
    description="Registra un usuario nuevo validando sus datos y correo electrónico.",
    response_description="Usuario creado correctamente.",
    responses={400: {"description": "Email duplicado."}, 422: {"description": "Datos inválidos."}},
)
def create_user(
    _headers: ApiHeadersDependency,
    _admin: AdminUserDependency,
    user_service: UserServiceDependency,
    user_data: UserCreate,
    response: Response,
):
    try:
        created_user = user_service.create_user(user_data.model_dump(mode="json"))
        response.headers["Location"] = f"/users/{created_user.id}"
        return created_user
    except DuplicateEmailError as error:
        raise_http_error(error)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Reemplazar un usuario",
    description="Reemplaza completamente la información de un usuario existente.",
    response_description="Usuario reemplazado correctamente.",
    responses={
        400: {"description": "Email duplicado."},
        404: {"description": "Usuario no encontrado."},
        422: {"description": "Datos inválidos."},
    },
)
def replace_user(
    _headers: ApiHeadersDependency,
    _admin: AdminUserDependency,
    user_service: UserServiceDependency,
    user_id: UserId,
    user_data: UserUpdate,
    _existing_user: UserByIdDependency,
):
    try:
        return user_service.update_user(user_id, user_data.model_dump(mode="json"))
    except (UserNotFoundError, DuplicateEmailError) as error:
        raise_http_error(error)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Actualizar parcialmente un usuario",
    description="Modifica únicamente los campos enviados para un usuario existente.",
    response_description="Usuario actualizado parcialmente.",
    responses={
        400: {"description": "Email duplicado o solicitud vacía."},
        404: {"description": "Usuario no encontrado."},
        422: {"description": "Datos inválidos."},
    },
)
def update_user(
    _headers: ApiHeadersDependency,
    _admin: AdminUserDependency,
    user_service: UserServiceDependency,
    user_id: UserId,
    user_data: UserPatch,
    _existing_user: UserByIdDependency,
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


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar un usuario",
    description="Elimina un usuario existente mediante su identificador.",
    response_description="Usuario eliminado correctamente; no se devuelve contenido.",
    responses={404: {"description": "Usuario no encontrado."}, 422: {"description": "ID inválido."}},
)
def delete_user(
    _headers: ApiHeadersDependency,
    _admin: AdminUserDependency,
    user_service: UserServiceDependency,
    user_id: UserId,
    _existing_user: UserByIdDependency,
):
    try:
        user_service.delete_user(user_id)
    except (UserNotFoundError, UserHasLoansError) as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
