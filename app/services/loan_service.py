from datetime import datetime
from typing import Optional

from sqlalchemy import and_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.models.device_model import Device
from app.models.loan_model import Loan
from app.models.user_model import User


class LoanNotFoundError(Exception):
    """Raised when a requested loan does not exist."""


class LoanUserNotFoundError(Exception):
    """Raised when the user requested for a loan does not exist."""


class LoanDeviceNotFoundError(Exception):
    """Raised when the device requested for a loan does not exist."""


class DeviceUnavailableError(Exception):
    """Raised when a device cannot be loaned."""


class LoanStateConflictError(Exception):
    """Raised when a requested transition conflicts with the loan state."""


class LoanService:
    def __init__(self, database: Session):
        self.database = database

    def create_loan(self, user_id: int, device_id: int) -> Loan:
        if self.database.get(User, user_id) is None:
            raise LoanUserNotFoundError(user_id)
        if self.database.get(Device, device_id) is None:
            raise LoanDeviceNotFoundError(device_id)

        reservation = self.database.execute(
            update(Device)
            .where(Device.id == device_id, Device.is_available.is_(True))
            .values(is_available=False)
        )
        if reservation.rowcount != 1:
            self.database.rollback()
            raise DeviceUnavailableError(device_id)

        loan = Loan(user_id=user_id, device_id=device_id)
        self.database.add(loan)
        try:
            self.database.commit()
        except IntegrityError as error:
            self.database.rollback()
            raise LoanStateConflictError(device_id) from error
        self.database.refresh(loan)
        return loan

    def get_loan(self, loan_id: int) -> Loan:
        loan = self.database.get(Loan, loan_id)
        if loan is None:
            raise LoanNotFoundError(loan_id)
        return loan

    def list_loans(self) -> list[Loan]:
        statement = select(Loan).order_by(Loan.id)
        return list(self.database.scalars(statement).all())

    def list_loan_details(
        self,
        status: Optional[str] = None,
        user_email: Optional[str] = None,
        device_type: Optional[str] = None,
        user_id: Optional[int] = None,
        device_id: Optional[int] = None,
    ) -> list[Loan]:
        conditions = []
        if status is not None:
            conditions.append(Loan.status == status)
        if user_email is not None:
            conditions.append(User.email.ilike(f"%{user_email}%"))
        if device_type is not None:
            conditions.append(Device.device_type.ilike(f"%{device_type}%"))
        if user_id is not None:
            conditions.append(Loan.user_id == user_id)
        if device_id is not None:
            conditions.append(Loan.device_id == device_id)

        statement = (
            select(Loan)
            .join(Loan.user)
            .join(Loan.device)
            .options(joinedload(Loan.user), joinedload(Loan.device))
            .order_by(Loan.id)
        )
        if conditions:
            statement = statement.where(and_(*conditions))
        return list(self.database.scalars(statement).unique().all())

    def list_user_loans(
        self,
        user_id: int,
        status: Optional[str] = None,
        user_email: Optional[str] = None,
        device_type: Optional[str] = None,
    ) -> list[Loan]:
        if self.database.get(User, user_id) is None:
            raise LoanUserNotFoundError(user_id)
        return self.list_loan_details(status, user_email, device_type, user_id=user_id)

    def list_device_loans(
        self,
        device_id: int,
        status: Optional[str] = None,
        user_email: Optional[str] = None,
        device_type: Optional[str] = None,
    ) -> list[Loan]:
        if self.database.get(Device, device_id) is None:
            raise LoanDeviceNotFoundError(device_id)
        return self.list_loan_details(status, user_email, device_type, device_id=device_id)

    def return_loan(self, loan_id: int) -> Loan:
        loan = self.get_loan(loan_id)
        if loan.status != "active":
            raise LoanStateConflictError(loan_id)
        loan.status = "returned"
        loan.return_date = datetime.utcnow()
        loan.device.is_available = True
        self.database.commit()
        self.database.refresh(loan)
        return loan

    def mark_overdue(self, loan_id: int, status: str) -> Loan:
        loan = self.get_loan(loan_id)
        if status == loan.status:
            return loan
        if status != "overdue" or loan.status != "active":
            raise LoanStateConflictError(loan_id)
        loan.status = "overdue"
        self.database.commit()
        self.database.refresh(loan)
        return loan