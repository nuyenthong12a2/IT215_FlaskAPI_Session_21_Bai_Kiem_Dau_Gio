from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from typing import List

from database import engine, Base, get_db
import models
import schemas


models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Management API - Department & Employee")



@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Tự động chuyển các lỗi vi phạm Schema Pydantic sang mã HTTP 422 chuẩn"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "statusCode": 422,
            "message": "Dữ liệu đầu vào không hợp lệ!",
            "data": None,
            "error": exc.errors(),
            "path": request.url.path
        }
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """Bọc lỗi Database/SQL tránh lộ mã thô hoặc Stack trace"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "statusCode": 500,
            "message": "Lỗi hệ thống CSDL!",
            "data": None,
            "error": "ERR-INTERNAL-DB",
            "path": request.url.path
        }
    )




@app.get(
    "/employees",
    response_model=schemas.BaseAPIResponse[List[schemas.EmployeeResponse]],
    status_code=status.HTTP_200_OK
)
def get_all_employees(request: Request, db: Session = Depends(get_db)):
    """API 1: Lấy danh sách nhân viên đính kèm thông tin phòng ban"""
    
    
    employees = db.query(models.Employee).options(joinedload(models.Employee.department)).all()

    return {
        "statusCode": 200,
        "message": "Lấy danh sách nhân viên thành công!",
        "data": employees,
        "error": None,
        "path": request.url.path
    }


@app.post(
    "/employees",
    response_model=schemas.BaseAPIResponse[schemas.EmployeeResponse],
    status_code=status.HTTP_201_CREATED
)
def create_employee(
    payload: schemas.EmployeeCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """API 2: Thêm mới nhân viên với kiểm tra ràng buộc phòng ban và trùng mã"""

   
    dept = db.query(models.Department).filter(models.Department.id == payload.department_id).first()
    if not dept:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "statusCode": 404,
                "message": "Không tìm thấy phòng ban ban yêu cầu!",
                "data": None,
                "error": "ERR-DEPT-01",
                "path": request.url.path
            }
        )

    
    existing_employee = db.query(models.Employee).filter(models.Employee.employee_code == payload.employee_code).first()
    if existing_employee:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "statusCode": 400,
                "message": "Mã nhân viên đã tồn tại trên hệ thống!",
                "data": None,
                "error": "ERR-EMPLOYEE-01",
                "path": request.url.path
            }
        )


    new_employee = models.Employee(
        employee_code=payload.employee_code,
        full_name=payload.full_name,
        email=payload.email,
        department_id=payload.department_id
    )
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "statusCode": 201,
            "message": "Thêm mới nhân viên thành công!",
            "data": {
                "id": new_employee.id,
                "employee_code": new_employee.employee_code,
                "full_name": new_employee.full_name,
                "email": new_employee.email,
                "department": {
                    "id": dept.id,
                    "department_code": dept.department_code,
                    "department_name": dept.department_name
                }
            },
            "error": None,
            "path": request.url.path
        }
    )