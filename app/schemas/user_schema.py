from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, EmailStr

class UserRole(str, Enum):
    ADMIN = "admin"
    SUPPORT = "support"
    USER = "user"

# Esquema para la creación de usuarios (Entrada)
class UserCreate(BaseModel):
    name: str = Field(..., min_length=3, description="Nombre del usuario (mínimo 3 caracteres)")
    email: EmailStr = Field(..., description="Correo electrónico válido")
    role: UserRole = Field(..., description="Rol del usuario: admin, support o user")
    is_active: bool = Field(default=True, description="Estado del usuario")


class UserUpdate(BaseModel):
    name: str = Field(..., min_length=3, description="Nombre del usuario")
    email: EmailStr = Field(..., description="Correo electrónico válido")
    role: UserRole = Field(..., description="Rol del usuario")
    is_active: bool = Field(..., description="Estado del usuario")


class UserPatch(BaseModel):
    name: Optional[str] = Field(None, min_length=3, description="Nombre del usuario")
    email: Optional[EmailStr] = Field(None, description="Correo electrónico válido")
    role: Optional[UserRole] = Field(None, description="Rol del usuario")
    is_active: Optional[bool] = Field(None, description="Estado del usuario")

# Esquema para la respuesta HTTP (Salida)
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Backward-compatible names used by the existing routes.
UserReplace = UserUpdate