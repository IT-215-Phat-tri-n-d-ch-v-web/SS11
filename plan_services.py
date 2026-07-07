from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
import model2, schemas

def get_all_plans(db: Session):
    return db.query(model2.SmartHomePlan).all()

def get_plan_by_id(db: Session, plan_id: int):
    plan = db.query(model2.SmartHomePlan).filter(model2.SmartHomePlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan

def create_plan(db: Session, plan_data: schemas.SmartHomePlanCreate):
    new_plan = model2.SmartHomePlan(
        plan_code=plan_data.plan_code,
        plan_name=plan_data.plan_name,
        device_quantity=plan_data.device_quantity,
        price=plan_data.price
    )
    try:
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)
        return new_plan
    except IntegrityError:
        db.rollback()  # Hoàn tác dữ liệu nếu xảy ra xung đột (như trùng unique plan_code)
        raise HTTPException(status_code=400, detail="Plan code already exists")
    except Exception:
        db.rollback()  # Hoàn tác dữ liệu nếu xảy ra lỗi hệ thống bất ngờ
        raise HTTPException(status_code=500, detail="Internal Server Error")