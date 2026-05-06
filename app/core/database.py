from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# Initialize database engine using core settings
engine = create_engine(settings.DATABASE_URL)

# Session factory for handling DB transactions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    """
    Dependency to provide a database session per request.
    Ensures the connection is closed after the response is sent.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
