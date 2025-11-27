from sqlalchemy import create_engine, text

# ✅ Connect to your SQLite database
engine = create_engine("sqlite:///./doc_users.db")

with engine.connect() as connection:
    # ✅ 1. Add start_time column
    try:
        connection.execute(text("ALTER TABLE slots ADD COLUMN start_time DATETIME"))
        print("✅ 'start_time' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'start_time':", e)

    # ✅ 2. Add end_time column
    try:
        connection.execute(text("ALTER TABLE slots ADD COLUMN end_time DATETIME"))
        print("✅ 'end_time' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'end_time':", e)
