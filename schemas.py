from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime, timezone

# Schema cho Request tạo mới (Validate theo yêu cầu)
class ParkingSlotCreate(BaseModel):
    slot_code: str = Field(..., max_length=50)
    zone_name: str = Field(..., min_length=3, max_length=255)
    max_weight: int = Field(..., gt=0)  # Lớn hơn 0
    is_available: Optional[bool] = True

# Schema để mapping dữ liệu trả về
class ParkingSlotResponse(BaseModel):
    id: int
    slot_code: str
    zone_name: str
    max_weight: int
    is_available: bool

    class Config:
        from_attributes = True

# Hàm hỗ trợ bọc dữ liệu thành 6 trường quy chuẩn
def format_response(status_code: int, message: str, path: str, data: Any = None, error: Any = None):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }