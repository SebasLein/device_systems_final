from typing import Annotated, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from pydantic import ValidationError

from app.dependencies.user_dependencies import UserServiceDependency
from app.models.user_model import User
from app.auth.security import decode_access_token
from app.schemas.auth_schema import TokenData
from app.services.user_service import UserNotFoundError


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    user_service: UserServiceDependency,
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales de autenticación inválidas.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token_data = TokenData.model_validate(decode_access_token(token))
        user_id = int(token_data.sub or "")
    except (JWTError, TypeError, ValueError, ValidationError) as error:
        raise unauthorized from error

    try:
        return user_service.get_user(user_id)
    except UserNotFoundError as error:
        raise unauthorized from error


def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La cuenta está desactivada.",
        )
    return current_user


CurrentActiveUserDependency = Annotated[User, Depends(get_current_active_user)]


def require_roles(roles: list[str]) -> Callable:
    def verify_role(current_user: CurrentActiveUserDependency) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permisos para realizar esta operación.",
            )
        return current_user

    return verify_role


require_admin = require_roles(["admin"])
require_admin_or_support = require_roles(["admin", "support"])
AdminUserDependency = Annotated[User, Depends(require_admin)]
AdminOrSupportUserDependency = Annotated[User, Depends(require_admin_or_support)]