from fastapi import APIRouter, Depends, HTTPException
from passlib.context import CryptContext
from sqlalchemy.orm import Session
import schemas
from models import user_models
from database import get_db
from utils.utils import get_current_user

router = APIRouter(tags=["Users"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------------- Get current user profile ----------------
@router.get("/user/me", response_model=schemas.UserOut)
def read_my_profile(current_user: user_models.User = Depends(get_current_user)):
    return current_user


# ---------------- Update profile for normal users ----------------
@router.put("/user/update-profile", response_model=schemas.UserOut)
def update_user_profile(
        update: schemas.UserUpdate,
        db: Session = Depends(get_db),
        current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "user":
        raise HTTPException(status_code=403, detail="Not authorized as user")

    if update.phone_number:
        current_user.phone_number = update.phone_number
    if update.date_of_birth:
        current_user.date_of_birth = update.date_of_birth

    db.commit()
    db.refresh(current_user)
    return current_user


# ---------------- Update profile for doctors ----------------
@router.put("/doctor/update-profile", response_model=schemas.UserOut)
def update_doctor_profile(
        update: schemas.UserUpdate,
        db: Session = Depends(get_db),
        current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Not authorized as doctor")

    if update.phone_number:
        current_user.phone_number = update.phone_number
    if update.date_of_birth:
        current_user.date_of_birth = update.date_of_birth

    db.commit()
    db.refresh(current_user)
    return current_user


# ---------------- Change password for normal users ----------------
@router.put("/user/change-password")
def change_user_password(
        data: schemas.ChangePassword,
        db: Session = Depends(get_db),
        current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "user":
        raise HTTPException(status_code=403, detail="Not authorized as user")

    if not pwd_context.verify(data.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    current_user.password = pwd_context.hash(data.new_password)
    db.commit()

    return {"message": "User password changed successfully"}


# ---------------- Change password for doctors ----------------
@router.put("/doctor/change-password")
def change_doctor_password(
        data: schemas.ChangePassword,
        db: Session = Depends(get_db),
        current_user: user_models.User = Depends(get_current_user)
):
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Not authorized as doctor")

    if not pwd_context.verify(data.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    current_user.password = pwd_context.hash(data.new_password)
    db.commit()

    return {"message": "Doctor password changed successfully"}
