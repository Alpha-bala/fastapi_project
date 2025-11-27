from sqlalchemy import create_engine, text

# ✅ Connect to your SQLite database (adjust if path is different)
engine = create_engine("sqlite:///./doc_users.db")

with engine.connect() as connection:
    # ✅ 1. Add is_pending column
    try:
        connection.execute(text("ALTER TABLE slots ADD COLUMN is_pending BOOLEAN DEFAULT 0"))
        print("✅ 'is_pending' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'is_pending':", e)

    # ✅ 2. Add pending_since column
    try:
        connection.execute(text("ALTER TABLE slots ADD COLUMN pending_since DATETIME"))
        print("✅ 'pending_since' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'pending_since':", e)
