from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
import model1, schemas

def get_all_slots(db: Session):
    return db.query(model1.ParkingSlot).all()

def get_slot_by_id(db: Session, slot_id: int):
    slot = db.query(model1.ParkingSlot).filter(model1.ParkingSlot.id == slot_id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Parking slot not found")
    return slot

def create_slot(db: Session, slot_data: schemas.ParkingSlotCreate):
    new_slot = model1.ParkingSlot(
        slot_code=slot_data.slot_code,
        zone_name=slot_data.zone_name,
        max_weight=slot_data.max_weight,
        is_available=slot_data.is_available
    )
    try:
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        return new_slot
    except IntegrityError:
        db.rollback() # Bắt buộc hoàn tác nếu có lỗi (ví dụ trùng slot_code)
        raise HTTPException(status_code=400, detail="Mã vị trí đỗ xe đã tồn tại (slot_code trùng lặp).")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Lỗi hệ thống khi lưu dữ liệu.")