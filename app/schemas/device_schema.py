from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DeviceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    serial_number: str = Field(..., min_length=1, max_length=100)
    device_type: str = Field(..., min_length=1, max_length=80)
    brand: str = Field(..., min_length=1, max_length=80)


class DeviceUpdate(DeviceCreate):
    is_available: bool = True


class DevicePatch(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    serial_number: Optional[str] = Field(None, min_length=1, max_length=100)
    device_type: Optional[str] = Field(None, min_length=1, max_length=80)
    brand: Optional[str] = Field(None, min_length=1, max_length=80)
    is_available: Optional[bool] = None


class DeviceResponse(BaseModel):
    id: int
    name: str
    serial_number: str
    device_type: str
    brand: str
    is_available: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)