from sqlalchemy import create_engine, text

# Make sure this path is correct for your SQLite DB
engine = create_engine("sqlite:///./doc_users.db")

with engine.connect() as connection:
    connection.execute(text("ALTER TABLE appointments ADD COLUMN amount INTEGER DEFAULT 200"))

print("✅ 'amount' column added successfully.")
