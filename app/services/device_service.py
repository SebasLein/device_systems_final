from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.device_model import Device
from app.models.loan_model import Loan


class DeviceNotFoundError(Exception):
    """Raised when a requested device does not exist."""


class DuplicateSerialNumberError(Exception):
    """Raised when a serial number is already assigned to another device."""


class DeviceHasLoansError(Exception):
    """Raised when a device with loan history is deleted."""


class DeviceAvailabilityConflictError(Exception):
    """Raised when an active loan prevents a device availability change."""


class DeviceService:
    def __init__(self, database: Session):
        self.database = database

    def list_devices(
        self,
        device_type: Optional[str] = None,
        is_available: Optional[bool] = None,
        brand: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[Device]:
        statement = select(Device).order_by(Device.id)
        if device_type is not None:
            statement = statement.where(Device.device_type == device_type)
        if is_available is not None:
            statement = statement.where(Device.is_available.is_(is_available))
        if brand is not None:
            statement = statement.where(Device.brand.ilike(f"%{brand}%"))
        if search:
            term = f"%{search}%"
            statement = statement.where(
                or_(
                    Device.name.ilike(term),
                    Device.serial_number.ilike(term),
                    Device.device_type.ilike(term),
                    Device.brand.ilike(term),
                )
            )
        return list(self.database.scalars(statement).all())

    def get_device(self, device_id: int) -> Device:
        device = self.database.get(Device, device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def create_device(self, device_data: dict) -> Device:
        serial_number = device_data["serial_number"]
        if self.database.scalar(
            select(Device.id).where(Device.serial_number == serial_number)
        ) is not None:
            raise DuplicateSerialNumberError(serial_number)

        device = Device(**device_data)
        self.database.add(device)
        try:
            self.database.commit()
        except IntegrityError as error:
            self.database.rollback()
            raise DuplicateSerialNumberError(serial_number) from error
        self.database.refresh(device)
        return device

    def update_device(self, device_id: int, device_data: dict) -> Device:
        device = self.get_device(device_id)
        if device_data.get("is_available") is True and self.database.scalar(
            select(Loan.id)
            .where(Loan.device_id == device_id, Loan.status.in_(("active", "overdue")))
            .limit(1)
        ) is not None:
            raise DeviceAvailabilityConflictError(device_id)
        serial_number = device_data.get("serial_number")
        if serial_number and self.database.scalar(
            select(Device.id).where(
                Device.serial_number == serial_number,
                Device.id != device_id,
            )
        ) is not None:
            raise DuplicateSerialNumberError(serial_number)

        for field, value in device_data.items():
            setattr(device, field, value)
        try:
            self.database.commit()
        except IntegrityError as error:
            self.database.rollback()
            raise DuplicateSerialNumberError(serial_number) from error
        self.database.refresh(device)
        return device

    def delete_device(self, device_id: int) -> None:
        device = self.get_device(device_id)
        if self.database.scalar(
            select(Loan.id).where(Loan.device_id == device_id).limit(1)
        ) is not None:
            raise DeviceHasLoansError(device_id)
        self.database.delete(device)
        self.database.commit()