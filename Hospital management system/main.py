from fastapi import FastAPI
from models import user_models
from database import Base,engine
from routers import auth,users,slots,appointments,razorpay_payments

app=FastAPI(title="Hospital Appointment Booking system1234")

@app.get("/")

def home():
    return {"message: welcome to Hospital Management System"}

# Create tables
user_models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(slots.router)
app.include_router(appointments.router)
app.include_router(razorpay_payments.router)