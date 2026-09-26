from typing import Annotated

from fastapi import Depends

from app.dependencies.database_dependency import DatabaseDependency
from app.services.device_service import DeviceService


def get_device_service(database: DatabaseDependency) -> DeviceService:
    return DeviceService(database)


DeviceServiceDependency = Annotated[DeviceService, Depends(get_device_service)]