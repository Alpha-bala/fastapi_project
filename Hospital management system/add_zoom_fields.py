from sqlalchemy import create_engine, text

# ✅ Connect to your SQLite database
engine = create_engine("sqlite:///./doc_users.db")  # Adjust path if needed

with engine.connect() as connection:
    # ✅ Add zoom_join_url
    try:
        connection.execute(text("ALTER TABLE appointments ADD COLUMN zoom_join_url TEXT"))
        print("✅ 'zoom_join_url' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'zoom_join_url':", e)

    # ✅ Add zoom_start_url
    try:
        connection.execute(text("ALTER TABLE appointments ADD COLUMN zoom_start_url TEXT"))
        print("✅ 'zoom_start_url' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'zoom_start_url':", e)

    # ✅ Add is_online
    try:
        connection.execute(text("ALTER TABLE appointments ADD COLUMN is_online BOOLEAN DEFAULT 0"))
        print("✅ 'is_online' column added successfully.")
    except Exception as e:
        print("⚠️ Could not add 'is_online':", e)
