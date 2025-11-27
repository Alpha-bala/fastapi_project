from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. Define your database URL (we're using SQLite here)
DATABASE_URL = "sqlite:///./doc_users.db"

# 2. Create engine to connect to the database
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# 3. Create a session factory
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# 4. Base class for creating models
Base = declarative_base()

# 5. Dependency to get DB session (used later in routers)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
