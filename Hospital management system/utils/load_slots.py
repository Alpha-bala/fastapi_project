import pandas as pd
from sqlalchemy.orm import Session
from models import user_models
from datetime import datetime

def load_slots_from_excel(file_path: str, db: Session):
    try:
        df = pd.read_excel(file_path)
        df.columns = [col.strip().lower() for col in df.columns]

        required_cols = {"doctor_id", "date", "time"}
        if not required_cols.issubset(df.columns):
            return {
                "message": "Missing required columns in Excel",
                "missing": list(required_cols - set(df.columns))
            }

        df["date"] = pd.to_datetime(df["date"]).dt.date

        added_slots = 0
        skipped_slots = 0

        for _, row in df.iterrows():
            doctor_id = int(row["doctor_id"])
            date_str = str(row["date"])
            time_str = str(row["time"]).strip()

            # Parse start_time from date + time
            try:
                start_time = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %I:%M %p")
            except ValueError:
                skipped_slots += 1
                continue

            # Check if slot already exists
            existing_slot = db.query(user_models.Slot).filter_by(
                doctor_id=doctor_id,
                date=date_str,
                time=time_str
            ).first()

            if existing_slot:
                skipped_slots += 1
                continue

            new_slot = user_models.Slot(
                doctor_id=doctor_id,
                date=date_str,
                time=time_str,
                is_booked=False,
                is_pending=False,
                pending_since=None,
                start_time=start_time,
                end_time=None
            )

            db.add(new_slot)
            added_slots += 1

        db.commit()
        return {
            "message": "Slots loaded successfully",
            "added": added_slots,
            "skipped": skipped_slots
        }

    except Exception as e:
        return {
            "message": "Error while loading slots",
            "error": str(e)
        }
