from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Path, Query, Request, status

from app.auth.rate_limiter import limiter
from app.dependencies.auth_dependency import AdminOrSupportUserDependency, CurrentActiveUserDependency
from app.dependencies.loan_dependencies import LoanServiceDependency
from app.schemas.loan_schema import LoanCreate, LoanDetailResponse, LoanResponse, LoanStatus, LoanUpdate
from app.services.loan_service import (
    DeviceUnavailableError,
    LoanDeviceNotFoundError,
    LoanNotFoundError,
    LoanStateConflictError,
    LoanUserNotFoundError,
)


router = APIRouter(tags=["Loans"])
LoanId = Annotated[int, Path(..., ge=1, description="ID del préstamo")]
UserId = Annotated[int, Path(..., ge=1, description="ID del usuario")]
DeviceId = Annotated[int, Path(..., ge=1, description="ID del dispositivo")]


def raise_loan_error(error: Exception) -> None:
    if isinstance(error, (LoanNotFoundError, LoanUserNotFoundError, LoanDeviceNotFoundError)):
        raise HTTPException(status_code=404, detail="Usuario, dispositivo o préstamo no encontrado.") from error
    if isinstance(error, DeviceUnavailableError):
        raise HTTPException(status_code=409, detail="El dispositivo no está disponible.") from error
    raise HTTPException(status_code=409, detail="La operación entra en conflicto con el estado actual del préstamo.") from error


@router.get("/loans", response_model=list[LoanResponse], summary="Listar préstamos")
def list_loans(
    _actor: AdminOrSupportUserDependency,
    loan_service: LoanServiceDependency,
    loan_status: Optional[LoanStatus] = Query(None, alias="status"),
):
    loans = loan_service.list_loans()
    if loan_status is None:
        return loans
    return [loan for loan in loans if loan.status == loan_status.value]


@router.post(
    "/loans",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"description": "Usuario o dispositivo no encontrado."}, 409: {"description": "Dispositivo no disponible."}},
    summary="Crear un préstamo",
)
@limiter.limit("10/minute")
def create_loan(
    request: Request,
    loan_data: LoanCreate,
    loan_service: LoanServiceDependency,
    current_user: CurrentActiveUserDependency,
):
    if (
        current_user.role not in ("admin", "support")
        and loan_data.user_id != current_user.id
    ):
        raise HTTPException(status_code=403, detail="Solo puede solicitar préstamos para su cuenta.")
    try:
        return loan_service.create_loan(loan_data.user_id, loan_data.device_id)
    except (LoanUserNotFoundError, LoanDeviceNotFoundError, DeviceUnavailableError, LoanStateConflictError) as error:
        raise_loan_error(error)


@router.get(
    "/loans/details",
    response_model=list[LoanDetailResponse],
    summary="Consultar préstamos con usuario y dispositivo",
)
def get_loan_details(
    _actor: AdminOrSupportUserDependency,
    loan_service: LoanServiceDependency,
    loan_status: Optional[LoanStatus] = Query(None, alias="status"),
    user_email: Optional[str] = Query(None),
    device_type: Optional[str] = Query(None),
):
    return loan_service.list_loan_details(
        status=loan_status.value if loan_status else None,
        user_email=user_email,
        device_type=device_type,
    )


@router.get(
    "/users/{user_id}/loans",
    response_model=list[LoanDetailResponse],
    responses={404: {"description": "Usuario no encontrado."}},
    summary="Consultar préstamos de un usuario",
)
def get_user_loans(
    user_id: UserId,
    current_user: CurrentActiveUserDependency,
    loan_service: LoanServiceDependency,
    loan_status: Optional[LoanStatus] = Query(None, alias="status"),
    user_email: Optional[str] = Query(None),
    device_type: Optional[str] = Query(None),
):
    if current_user.role not in ("admin", "support") and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Solo puede consultar sus propios préstamos.")
    try:
        return loan_service.list_user_loans(
            user_id,
            loan_status.value if loan_status else None,
            user_email,
            device_type,
        )
    except LoanUserNotFoundError as error:
        raise_loan_error(error)


@router.get(
    "/devices/{device_id}/loans",
    response_model=list[LoanDetailResponse],
    responses={404: {"description": "Dispositivo no encontrado."}},
    summary="Consultar préstamos de un dispositivo",
)
def get_device_loans(
    device_id: DeviceId,
    _actor: AdminOrSupportUserDependency,
    loan_service: LoanServiceDependency,
    loan_status: Optional[LoanStatus] = Query(None, alias="status"),
    user_email: Optional[str] = Query(None),
    device_type: Optional[str] = Query(None),
):
    try:
        return loan_service.list_device_loans(
            device_id,
            loan_status.value if loan_status else None,
            user_email,
            device_type,
        )
    except LoanDeviceNotFoundError as error:
        raise_loan_error(error)


@router.get(
    "/loans/{loan_id}",
    response_model=LoanResponse,
    responses={404: {"description": "Préstamo no encontrado."}},
    summary="Consultar un préstamo",
)
def get_loan(
    loan_id: LoanId,
    loan_service: LoanServiceDependency,
    _actor: AdminOrSupportUserDependency,
):
    try:
        return loan_service.get_loan(loan_id)
    except LoanNotFoundError as error:
        raise_loan_error(error)


@router.patch(
    "/loans/{loan_id}",
    response_model=LoanResponse,
    responses={400: {"description": "Solicitud vacía."}, 404: {"description": "Préstamo no encontrado."}, 409: {"description": "Transición inválida."}},
    summary="Actualizar el estado de un préstamo",
)
def update_loan(
    loan_id: LoanId,
    loan_data: LoanUpdate,
    loan_service: LoanServiceDependency,
    _actor: AdminOrSupportUserDependency,
):
    if loan_data.status is None:
        raise HTTPException(status_code=400, detail="Debe indicar el estado que desea asignar.")
    try:
        return loan_service.mark_overdue(loan_id, loan_data.status.value)
    except (LoanNotFoundError, LoanStateConflictError) as error:
        raise_loan_error(error)


@router.patch(
    "/loans/{loan_id}/return",
    response_model=LoanResponse,
    responses={404: {"description": "Préstamo no encontrado."}, 409: {"description": "El préstamo no está activo."}},
    summary="Registrar la devolución de un préstamo",
)
def return_loan(
    loan_id: LoanId,
    loan_service: LoanServiceDependency,
    _actor: AdminOrSupportUserDependency,
):
    try:
        return loan_service.return_loan(loan_id)
    except (LoanNotFoundError, LoanStateConflictError) as error:
        raise_loan_error(error)