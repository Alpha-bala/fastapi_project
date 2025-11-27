from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Date
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String)
    phone_number = Column(String, nullable=True)
    date_of_birth = Column(Date, nullable=True)
    role = Column(String, default="user")  # 'user' or 'doctor'
    specialization = Column(String, nullable=True)  # Only for doctors

class Slot(Base):
    __tablename__ = "slots"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer)
    date = Column(String)
    time = Column(String)
    is_booked = Column(Boolean, default=False)
    is_pending = Column(Boolean, default=False)
    pending_since = Column(DateTime, nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"))
    doctor_id = Column(Integer, ForeignKey("users.id"))
    slot_id = Column(Integer, ForeignKey("slots.id"))
    status = Column(String, default="confirmed")
    amount = Column(Integer, nullable=False)
    zoom_join_url = Column(String, nullable=True)
    zoom_start_url = Column(String, nullable=True)
    is_online = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)



