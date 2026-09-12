from typing import List, Optional
from fastapi import APIRouter, HTTPException, Status, Response, Query, Path
from app.schemas.user_schema import UserCreate, UserResponse, UserRole

router = APIRouter(prefix="/users", tags=["Users"])

# Base de datos simulada en memoria
db_users: List[dict] = [
    {"id": 1, "name": "Carlos Gómez", "email": "carlos@example.com", "role": "admin", "is_active": True},
    {"id": 2, "name": "Ana López", "email": "ana@example.com", "role": "support", "is_active": True},
    {"id": 3, "name": "Beatriz Peña", "email": "beatriz@example.com", "role": "user", "is_active": False},
]

# Función auxiliar para agregar cabeceras personalizadas requeridas por la guía
def set_custom_headers(response: Response):
    response.headers["X-App-Name"] = "device_systems"
    response.headers["X-API-Version"] = "1.0"

@router.get("", response_model=List[UserResponse])
def get_users(
    response: Response,
    role: Optional[UserRole] = Query(None, description="Filtrar por rol de usuario"),
    is_active: Optional[bool] = Query(None, description="Filtrar por estado activo/inactivo")
):
    set_custom_headers(response)
    filtered = db_users

    if role is not None:
        filtered = [u for u in filtered if u["role"] == role.value]
    if is_active is not None:
        filtered = [u for u in filtered if u["is_active"] == is_active]

    return filtered

@router.get("/{user_id}", response_model=UserResponse)
def get_user_by_id(
    response: Response,
    user_id: int = Path(..., ge=1, description="ID del usuario a buscar")
):
    set_custom_headers(response)
    user = next((u for u in db_users if u["id"] == user_id), None)
    
    if not user:
        raise HTTPException(
            status_code=Status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado"
        )
    return user

@router.post("", response_model=UserResponse, status_code=Status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, response: Response):
    set_custom_headers(response)
    
    # Validar correo duplicado
    if any(u["email"] == user_data.email for u in db_users):
        raise HTTPException(
            status_code=Status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico ya se encuentra registrado."
        )

    new_id = max([u["id"] for u in db_users], default=0) + 1
    new_user = {
        "id": new_id,
        "name": user_data.name,
        "email": user_data.email,
        "role": user_data.role.value,
        "is_active": user_data.is_active
    }
    
    db_users.append(new_user)
    return new_user