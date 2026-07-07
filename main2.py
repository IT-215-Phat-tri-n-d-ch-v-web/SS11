from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy import text
from sqlalchemy.orm import Session

import model2, schemas2, plan_services
from database2 import engine, get_db

# Tự động đồng bộ cấu trúc bảng xuống cơ sở dữ liệu MySQL
model2.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- Xử lý ngoại lệ chuẩn hóa phản hồi lỗi thành cấu trúc 6 trường ---

@app.get("/test-connections")
def test_connections(db: Session = Depends(get_db)):
    try:
        db.execute(text('SELECT 1'))
        return {
            "message": "Kết nối thành công!"
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Lỗi không kết nối được {str(e)}")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    error_type = "Not Found" if exc.status_code == 404 else "Bad Request"
    if exc.status_code == 500:
        error_type = "Internal Server Error"
        
    return JSONResponse(
        status_code=exc.status_code,
        content=schemas2.format_response(
            status_code=exc.status_code,
            message=exc.detail,
            path=request.url.path,
            error=error_type
        )
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=schemas2.format_response(
            status_code=422,
            message="Dữ liệu đầu vào không tuân thủ quy tắc xử lý",
            path=request.url.path,
            error="Unprocessable Entity",
            data=exc.errors()
        )
    )

# --- Các tuyến đường API (Endpoints) ---

@app.post("/smart-home-plans", status_code=201)
def create_new_smart_home_plan(plan: schemas2.SmartHomePlanCreate, request: Request, db: Session = Depends(get_db)):
    new_plan = plan_services.create_plan(db, plan)
    plan_dump = schemas2.SmartHomePlanResponse.model_validate(new_plan).model_dump()
    return schemas2.format_response(
        status_code=201,
        message="Thêm mới gói thiết bị thành công",
        path=request.url.path,
        data=plan_dump
    )

@app.get("/smart-home-plans", status_code=200)
def get_all_smart_home_plans(request: Request, db: Session = Depends(get_db)):
    plans = plan_services.get_all_plans(db)
    plans_dump = [schemas2.SmartHomePlanResponse.model_validate(p).model_dump() for p in plans]
    return schemas2.format_response(
        status_code=200,
        message="Lấy danh sách thành công",
        path=request.url.path,
        data=plans_dump
    )

@app.get("/smart-home-plans/{plan_id}", status_code=200)
def get_smart_home_plan_detail(plan_id: int, request: Request, db: Session = Depends(get_db)):
    plan = plan_services.get_plan_by_id(db, plan_id)
    plan_dump = schemas2.SmartHomePlanResponse.model_validate(plan).model_dump()
    return schemas2.format_response(
        status_code=200,
        message="Lấy chi tiết gói thiết bị thành công",
        path=request.url.path,
        data=plan_dump
    )