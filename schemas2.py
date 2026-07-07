from pydantic import BaseModel, Field
from typing import Any
from datetime import datetime, timezone

# Xác thực dữ liệu đầu vào (Request Validation)
class SmartHomePlanCreate(BaseModel):
    plan_code: str = Field(..., max_length=50, description="Mã gói thiết bị không được để trống")
    plan_name: str = Field(..., min_length=1, max_length=255, description="Tên gói thiết bị không được để trống")
    device_quantity: int = Field(..., gt=0, description="Số lượng thiết bị phải lớn hơn 0")
    price: float = Field(..., gt=0.0, description="Đơn giá phải là số thực lớn hơn 0")

# Cấu trúc dữ liệu đầu ra để ánh xạ từ SQLAlchemy Model
class SmartHomePlanResponse(BaseModel):
    id: int
    plan_code: str
    plan_name: str
    device_quantity: int
    price: float

    class Config:
        from_attributes = True

# Hàm tiện ích chuẩn hóa cấu trúc phản hồi JSON thành 6 trường
def format_response(status_code: int, message: str, path: str, data: Any = None, error: Any = None):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }