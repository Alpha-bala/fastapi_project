from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
from models import user_models
import os
import razorpay
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(tags=["Razorpay"])
templates = Jinja2Templates(directory="templates")

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

@router.get("/razorpay/pay_appointment", response_class=HTMLResponse)
def render_payment_page(
    request: Request,
    order_id: str,
    appointment_id: int,
    db: Session = Depends(get_db)
):
    # Fetch appointment details
    appointment = db.query(user_models.Appointment).filter_by(id=appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    amount = appointment.amount  # ₹ in rupees

    return templates.TemplateResponse("pay_for_appointment.html", {
        "request": request,
        "razorpay_key": RAZORPAY_KEY_ID,
        "order_id": order_id,
        "amount": amount * 100,  # convert ₹ to paisa
        "appointment_id": appointment_id
    })
