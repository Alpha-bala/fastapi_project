from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import os
import pandas as pd
from datetime import datetime

from database import get_db
from utils.utils import get_current_user
from models import user_models
import schemas
from utils.load_slots import load_slots_from_excel

router = APIRouter(tags=["Slots"])


# ------------------- Upload Slot (Doctor Only) -------------------
@router.post("/doctor/upload-slot", response_model=schemas.SlotOut)
def upload_slot(
    slot: schemas.SlotCreate,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can upload slots.")

    try:
        start_time = datetime.strptime(f"{slot.date} {slot.time}", "%Y-%m-%d %I:%M %p")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use 'HH:MM AM/PM' format.")

    new_slot = user_models.Slot(
        doctor_id=current_user.id,
        date=slot.date,
        time=slot.time,
        is_booked=False,
        start_time=start_time
    )
    db.add(new_slot)
    db.commit()
    return new_slot


# ------------------- Update Slot (Doctor Only) -------------------
@router.put("/doctor/update-slot/{slot_id}", response_model=schemas.SlotOut)
def update_slot(
    slot_id: int,
    slot_data: schemas.SlotUpdate,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can update slots.")

    slot = db.query(user_models.Slot).filter_by(id=slot_id, doctor_id=current_user.id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found or not your slot.")
    if slot.is_booked:
        raise HTTPException(status_code=400, detail="Cannot update a booked slot.")

    if slot_data.date:
        slot.date = slot_data.date
    if slot_data.time:
        slot.time = slot_data.time

    if slot.date and slot.time:
        try:
            slot.start_time = datetime.strptime(f"{slot.date} {slot.time}", "%Y-%m-%d %I:%M %p")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date/time format during update.")

    db.commit()
    return slot


# ------------------- Delete Slot (Doctor Only) -------------------
@router.delete("/doctor/delete-slot/{slot_id}")
def delete_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can delete slots.")

    slot = db.query(user_models.Slot).filter_by(id=slot_id, doctor_id=current_user.id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found or not your slot.")
    if slot.is_booked:
        raise HTTPException(status_code=400, detail="Cannot delete a booked slot.")

    db.delete(slot)
    db.commit()
    return {"message": "Slot deleted successfully"}


# ------------------- View Available Slots (User Only) -------------------
@router.get("/user/slots/available", response_model=list[schemas.SlotOut])
def get_available_slots(
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "user":
        raise HTTPException(status_code=403, detail="Only users can view available slots.")

    return db.query(user_models.Slot).filter_by(is_booked=False).all()


@router.post("/doctor/load-slots-from-static-file")
def load_slots_from_static_file(
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can load slots.")

    file_path = "static/sample_slots.xlsx"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Excel file not found.")

    result = load_slots_from_excel(file_path, db)

    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return result