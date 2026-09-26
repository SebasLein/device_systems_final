from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.device_schema import DeviceResponse
from app.schemas.user_schema import UserResponse


class LoanStatus(str, Enum):
    ACTIVE = "active"
    RETURNED = "returned"
    OVERDUE = "overdue"


class LoanCreate(BaseModel):
    user_id: int = Field(..., ge=1)
    device_id: int = Field(..., ge=1)


class LoanUpdate(BaseModel):
    status: Optional[LoanStatus] = None


class LoanResponse(BaseModel):
    id: int
    user_id: int
    device_id: int
    loan_date: datetime
    return_date: Optional[datetime]
    status: LoanStatus

    model_config = ConfigDict(from_attributes=True)


class LoanDetailResponse(LoanResponse):
    user: UserResponse
    device: DeviceResponse