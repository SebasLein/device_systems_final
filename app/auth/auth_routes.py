from typing import Annotated

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import ValidationError

from app.auth.rate_limiter import limiter
from app.auth.security import create_access_token, get_password_hash, verify_password
from app.dependencies.auth_dependency import CurrentActiveUserDependency
from app.dependencies.user_dependencies import UserServiceDependency
from app.models.user_model import User
from app.schemas.auth_schema import Token, UserLogin, UserRegister
from app.schemas.user_schema import UserResponse
from app.services.user_service import DuplicateEmailError, UserNotFoundError


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "El email ya está registrado."}},
    summary="Registrar una cuenta",
)
@limiter.limit("3/minute")
def register(
    request: Request,
    user_data: UserRegister,
    user_service: UserServiceDependency,
):
    values = user_data.model_dump(exclude={"password"}, mode="json")
    values.update(
        role="user",
        is_active=True,
        hashed_password=get_password_hash(user_data.password),
    )
    try:
        return user_service.create_user(values)
    except DuplicateEmailError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El correo electrónico ya se encuentra registrado.",
        ) from error


@router.post(
    "/login",
    response_model=Token,
    summary="Iniciar sesión",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": UserLogin.model_json_schema()},
                "application/x-www-form-urlencoded": {
                    "schema": {
                        "type": "object",
                        "required": ["username", "password"],
                        "properties": {
                            "username": {"type": "string", "format": "email"},
                            "password": {"type": "string", "format": "password"},
                        },
                    }
                },
            },
        }
    },
)
@limiter.limit("5/minute")
async def login(request: Request, user_service: UserServiceDependency):
    content_type = request.headers.get("content-type", "")
    try:
        if "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
            form = await request.form()
            credentials = UserLogin.model_validate(
                {
                    "email": form.get("username") or form.get("email"),
                    "password": form.get("password"),
                }
            )
        else:
            credentials = UserLogin.model_validate(await request.json())
    except (ValidationError, ValueError) as error:
        detail = error.errors() if isinstance(error, ValidationError) else "Credenciales inválidas."
        raise HTTPException(status_code=422, detail=detail) from error

    try:
        user = user_service.get_user_by_email(str(credentials.email))
    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    if not user.is_active or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return Token(access_token=token)


@router.get(
    "/me",
    response_model=UserResponse,
    tags=["Security"],
    summary="Consultar la cuenta autenticada",
)
def get_me(current_user: CurrentActiveUserDependency):
    return current_user