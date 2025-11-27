from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date

# --------------------- User Registration/Login ---------------------
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    phone_number: Optional[str] = None
    date_of_birth: Optional[date] = None
    role: str = "user"
    specialization: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    phone_number: Optional[str] = None
    date_of_birth: Optional[date] = None
    role: str
    specialization: Optional[str]

    class Config:
        orm_mode = True

# --------------------- Slot ---------------------
class SlotCreate(BaseModel):
    date: str
    time: str

class SlotOut(BaseModel):
    id: int
    doctor_id: int
    date: str
    time: str
    is_booked: bool
    pending_since: Optional[datetime] = None

    class Config:
        orm_mode = True

class SlotUpdate(BaseModel):
    date: Optional[str] = None
    time: Optional[str] = None

# --------------------- Appointment ---------------------
class AppointmentCreate(BaseModel):
    slot_id: int
    doctor_id: int
    amount: int
    is_online: bool  # ✅ Add this line


# For PATIENT
class AppointmentOutUser(BaseModel):
    id: int
    doctor_id: int
    slot_id: int
    amount: int
    status: str
    zoom_join_url: Optional[str]
    is_online: bool

    class Config:
        orm_mode = True

# For DOCTOR
class AppointmentOutDoctor(BaseModel):
    id: int
    patient_id: int
    slot_id: int
    amount: int
    status: str
    zoom_start_url: Optional[str]
    is_online: bool

    class Config:
        orm_mode = True



# --------------------- User Profile Update ---------------------
class UserUpdate(BaseModel):
    phone_number: Optional[str] = None
    date_of_birth: Optional[date] = None

# --------------------- Password Change ---------------------
class ChangePassword(BaseModel):
    old_password: str
    new_password: str
