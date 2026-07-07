from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.exceptions import RequestValidationError

import model1, schemas, parking_services
from database1 import engine, get_db

model1.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Parking Lot Management",
    description="Đây là API dùng để quản lý bãi đỗ xe",
    version="1.1.0"
)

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
    return JSONResponse(
        status_code=exc.status_code,
        content=schemas.format_response(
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
        content=schemas.format_response(
            status_code=422,
            message="Dữ liệu đầu vào không hợp lệ",
            path=request.url.path,
            error="Validation Error",
            data=exc.errors()
        )
    )


@app.post("/parking-slots", status_code=201)
def create_parking_slot(slot: schemas.ParkingSlotCreate, request: Request, db: Session = Depends(get_db)):
    new_slot = parking_services.create_slot(db, slot)
    return schemas.format_response(
        status_code=201,
        message="Thêm vị trí đỗ xe thành công",
        path=request.url.path,
        data=schemas.ParkingSlotResponse.model_validate(new_slot).model_dump()
    )

@app.get("/parking-slots", status_code=200)
def get_parking_slots(request: Request, db: Session = Depends(get_db)):
    slots = parking_services.get_all_slots(db)
    data = [schemas.ParkingSlotResponse.model_validate(slot).model_dump() for slot in slots]
    return schemas.format_response(
        status_code=200,
        message="Lấy danh sách vị trí đỗ xe thành công",
        path=request.url.path,
        data=data
    )

@app.get("/parking-slots/{slot_id}", status_code=200)
def get_parking_slot_detail(slot_id: int, request: Request, db: Session = Depends(get_db)):
    # Nếu không tìm thấy, Exception 404 trong service sẽ bị ném ra và Exception Handler sẽ lo phần format
    slot = parking_services.get_slot_by_id(db, slot_id) 
    return schemas.format_response(
        status_code=200,
        message="Lấy thông tin chi tiết thành công",
        path=request.url.path,
        data=schemas.ParkingSlotResponse.model_validate(slot).model_dump()
    )