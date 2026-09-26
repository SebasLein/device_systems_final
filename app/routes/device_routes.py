from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from app.dependencies.auth_dependency import AdminOrSupportUserDependency, AdminUserDependency
from app.dependencies.device_dependencies import DeviceServiceDependency
from app.schemas.device_schema import DeviceCreate, DevicePatch, DeviceResponse, DeviceUpdate
from app.services.device_service import (
    DeviceAvailabilityConflictError,
    DeviceHasLoansError,
    DeviceNotFoundError,
    DuplicateSerialNumberError,
)


router = APIRouter(prefix="/devices", tags=["Devices"])
DeviceId = Annotated[int, Path(..., ge=1, description="ID del dispositivo")]


def raise_device_error(error: Exception) -> None:
    if isinstance(error, DeviceNotFoundError):
        raise HTTPException(status_code=404, detail="Dispositivo no encontrado") from error
    if isinstance(error, DeviceHasLoansError):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un dispositivo con historial de préstamos.",
        ) from error
    if isinstance(error, DeviceAvailabilityConflictError):
        raise HTTPException(
            status_code=409,
            detail="No se puede liberar un dispositivo con un préstamo activo.",
        ) from error
    raise HTTPException(
        status_code=400,
        detail="El número de serie ya se encuentra registrado.",
    ) from error


@router.get("", response_model=list[DeviceResponse], summary="Listar dispositivos")
def list_devices(
    device_service: DeviceServiceDependency,
    device_type: Optional[str] = Query(None),
    is_available: Optional[bool] = Query(None),
    brand: Optional[str] = Query(None),
    search: Optional[str] = Query(None, description="Busca por nombre, serie, tipo o marca"),
):
    return device_service.list_devices(device_type, is_available, brand, search)


@router.get(
    "/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Dispositivo no encontrado."}},
    summary="Consultar un dispositivo",
)
def get_device(device_id: DeviceId, device_service: DeviceServiceDependency):
    try:
        return device_service.get_device(device_id)
    except DeviceNotFoundError as error:
        raise_device_error(error)


@router.post(
    "",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"description": "Número de serie duplicado."}},
    summary="Registrar un dispositivo",
)
def create_device(
    device_data: DeviceCreate,
    device_service: DeviceServiceDependency,
    _actor: AdminOrSupportUserDependency,
):
    try:
        return device_service.create_device(device_data.model_dump())
    except DuplicateSerialNumberError as error:
        raise_device_error(error)


@router.put(
    "/{device_id}",
    response_model=DeviceResponse,
    responses={400: {"description": "Número de serie duplicado."}, 404: {"description": "No encontrado."}, 409: {"description": "Tiene un préstamo activo."}},
    summary="Reemplazar un dispositivo",
)
def replace_device(
    device_id: DeviceId,
    device_data: DeviceUpdate,
    device_service: DeviceServiceDependency,
    _actor: AdminOrSupportUserDependency,
):
    try:
        return device_service.update_device(device_id, device_data.model_dump())
    except (DeviceNotFoundError, DuplicateSerialNumberError, DeviceAvailabilityConflictError) as error:
        raise_device_error(error)


@router.patch(
    "/{device_id}",
    response_model=DeviceResponse,
    responses={400: {"description": "Solicitud vacía o número de serie duplicado."}, 404: {"description": "No encontrado."}, 409: {"description": "Tiene un préstamo activo."}},
    summary="Actualizar parcialmente un dispositivo",
)
def patch_device(
    device_id: DeviceId,
    device_data: DevicePatch,
    device_service: DeviceServiceDependency,
    _actor: AdminOrSupportUserDependency,
):
    update_data = device_data.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="Debe enviar al menos un campo.")
    try:
        return device_service.update_device(device_id, update_data)
    except (DeviceNotFoundError, DuplicateSerialNumberError, DeviceAvailabilityConflictError) as error:
        raise_device_error(error)


@router.delete(
    "/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "No encontrado."}, 409: {"description": "Tiene historial de préstamos."}},
    summary="Eliminar un dispositivo",
)
def delete_device(
    device_id: DeviceId,
    device_service: DeviceServiceDependency,
    _admin: AdminUserDependency,
):
    try:
        device_service.delete_device(device_id)
    except (DeviceNotFoundError, DeviceHasLoansError) as error:
        raise_device_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)