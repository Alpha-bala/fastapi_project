from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
from database import get_db
from models import user_models
import schemas
from utils.utils import get_current_user
from utils.pdf_generator import generate_receipt
from utils.zoom_utils import create_zoom_meeting
import razorpay, uuid, os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"]
)

RAZORPAY_CLIENT = razorpay.Client(
    auth=(os.getenv("RAZORPAY_KEY_ID"), os.getenv("RAZORPAY_KEY_SECRET"))
)

# ---------------------- 1. Initiate Booking ----------------------
@router.post("/user/initiate_booking")
def initiate_booking(
    request: schemas.AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    release_expired_pending_slots(db)

    slot = db.query(user_models.Slot).filter_by(
        id=request.slot_id, is_booked=False, is_pending=False
    ).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not available")

    slot.is_pending = True
    slot.pending_since = datetime.utcnow()

    appointment = user_models.Appointment(
        patient_id=current_user.id,
        doctor_id=request.doctor_id,
        slot_id=slot.id,
        status="pending",
        amount=request.amount,
        is_online=request.is_online
    )
    db.add(appointment)
    db.commit()

    order = RAZORPAY_CLIENT.order.create({
        "amount": request.amount * 100,
        "currency": "INR",
        "receipt": f"rcp_{uuid.uuid4().hex[:10]}",
        "payment_capture": 1
    })

    return {
        "message": "Slot allotted. Please proceed to payment.",
        "appointment_id": appointment.id,
        "order_id": order["id"],
        "razorpay_key": os.getenv("RAZORPAY_KEY_ID"),
        "next_step": f"/razorpay/pay_appointment?order_id={order['id']}&appointment_id={appointment.id}"
    }

# ---------------------- 2. Confirm Booking ----------------------
@router.get("/user/confirm_booking")
async def confirm_booking(
    appointment_id: int,
    payment_id: str,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    appointment = db.query(user_models.Appointment).filter_by(id=appointment_id).first()

    if not appointment or appointment.patient_id != current_user.id:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if appointment.status == "confirmed":
        return {"message": "Appointment already confirmed"}

    slot = db.query(user_models.Slot).filter_by(id=appointment.slot_id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")

    slot.is_booked = True
    slot.is_pending = False
    slot.pending_since = None
    appointment.status = "confirmed"

    if appointment.is_online:
        try:
            zoom_data = await create_zoom_meeting(
                topic=f"Consultation with Dr. {current_user.username}",
                start_time=slot.start_time
            )
            appointment.zoom_join_url = zoom_data["join_url"]
            appointment.zoom_start_url = zoom_data["start_url"]
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Zoom meeting creation failed: {str(e)}")

    db.commit()

    try:
        generate_receipt(appointment=appointment, user=current_user)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Receipt generation failed: {str(e)}")

    return {"message": "Appointment confirmed and payment successful"}

# ---------------------- 3. View My Appointments ----------------------
@router.get("/user/my_appointments", response_model=list[schemas.AppointmentOutUser])
def get_my_appointments(
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    return db.query(user_models.Appointment).filter(
        user_models.Appointment.patient_id == current_user.id
    ).all()

# ---------------------- 4. Doctor's Appointments ----------------------
@router.get("/doctor_appointments", response_model=list[schemas.AppointmentOutDoctor])
def doctor_appointments(
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can view appointments.")

    return db.query(user_models.Appointment).filter(
        user_models.Appointment.doctor_id == current_user.id
    ).all()

# ---------------------- 5. Cancel Appointment ----------------------
@router.post("/user/{appointment_id}/cancel")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    appointment = db.query(user_models.Appointment).filter_by(id=appointment_id).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if appointment.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only cancel your own appointments")

    if appointment.status == "cancelled":
        raise HTTPException(status_code=400, detail="Appointment already cancelled")

    slot = db.query(user_models.Slot).filter_by(id=appointment.slot_id).first()
    if slot:
        slot.is_booked = False
        slot.is_pending = False
        slot.pending_since = None

    appointment.status = "cancelled"
    db.commit()

    return {"message": "Appointment cancelled successfully"}

# ---------------------- 6. Reschedule Appointment ----------------------
@router.put("/user/reschedule_appointment/{appointment_id}", response_model=schemas.AppointmentOutUser)
def reschedule_appointment(
    appointment_id: int,
    new_slot: schemas.AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: user_models.User = Depends(get_current_user)
):
    appointment = db.query(user_models.Appointment).filter_by(id=appointment_id).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if appointment.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only reschedule your own appointments")

    if appointment.status == "cancelled":
        raise HTTPException(status_code=400, detail="Cannot reschedule a cancelled appointment")

    slot = db.query(user_models.Slot).filter_by(
        id=new_slot.slot_id, is_booked=False, is_pending=False
    ).first()
    if not slot:
        raise HTTPException(status_code=404, detail="New slot not available")

    old_slot = db.query(user_models.Slot).filter_by(id=appointment.slot_id).first()
    if old_slot:
        old_slot.is_booked = False
        old_slot.is_pending = False
        old_slot.pending_since = None

    slot.is_booked = True
    appointment.slot_id = new_slot.slot_id
    appointment.doctor_id = new_slot.doctor_id

    db.commit()
    return appointment

# ---------------------- 7. Release Expired Pending Slots ----------------------
def release_expired_pending_slots(db: Session, timeout_minutes=15):
    timeout_threshold = datetime.utcnow() - timedelta(minutes=timeout_minutes)
    expired_slots = db.query(user_models.Slot).filter(
        and_(
            user_models.Slot.is_pending == True,
            user_models.Slot.pending_since <= timeout_threshold
        )
    ).all()

    for slot in expired_slots:
        slot.is_pending = False
        slot.pending_since = None

    db.commit()
