from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Generic, TypeVar



class DepartmentResponse(BaseModel):
    id: int
    department_code: str
    department_name: str

    class Config:
        from_attributes = True


class EmployeeCreate(BaseModel):
    employee_code: str = Field(..., min_length=3, max_length=20)
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    department_id: int = Field(..., ge=1)


class EmployeeResponse(BaseModel):
    id: int
    employee_code: str
    full_name: str
    email: EmailStr
    department: DepartmentResponse

    class Config:
        from_attributes = True




T = TypeVar("T")

class BaseAPIResponse(BaseModel, Generic[T]):
    statusCode: int
    message: str
    data: Optional[T] = None
    error: Optional[str] = None
    path: str