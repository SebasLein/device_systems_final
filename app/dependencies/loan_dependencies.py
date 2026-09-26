from typing import Annotated

from fastapi import Depends

from app.dependencies.database_dependency import DatabaseDependency
from app.services.loan_service import LoanService


def get_loan_service(database: DatabaseDependency) -> LoanService:
    return LoanService(database)


LoanServiceDependency = Annotated[LoanService, Depends(get_loan_service)]