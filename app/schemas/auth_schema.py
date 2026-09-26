from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    name: str = Field(..., min_length=3, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, password: str) -> str:
        if len(password) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        if len(password.encode("utf-8")) > 72:
            raise ValueError("La contraseña no puede superar 72 bytes con bcrypt.")
        if any(character.isspace() for character in password):
            raise ValueError("La contraseña no puede contener espacios en blanco.")
        if not any(character.isupper() for character in password):
            raise ValueError("La contraseña debe incluir al menos una mayúscula.")
        if not any(character.islower() for character in password):
            raise ValueError("La contraseña debe incluir al menos una minúscula.")
        if not any(character.isdigit() for character in password):
            raise ValueError("La contraseña debe incluir al menos un número.")
        return password


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)