"""
Database connection and session management.
Uses SQLAlchemy with PostgreSQL.
"""
import os
import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/Vectra_bot")

# Create engine with connection pooling for production use
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before use
    echo=os.getenv("LOG_LEVEL", "INFO").upper() == "DEBUG"
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def init_db() -> None:
    """
    Initialize database tables.
    Called on application startup.
    """
    from bot.models import User, UserAnswer, ScheduledMessage  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized")


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    Ensures proper cleanup and error handling.
    
    Usage:
        with get_db_session() as session:
            user = session.query(User).filter_by(telegram_id=123).first()
    """
    from sqlalchemy.exc import SQLAlchemyError
    
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Database error: {e}")
        raise
    except Exception:
        # Non-database errors (like Telegram timeouts) - still commit if possible
        try:
            session.commit()
        except SQLAlchemyError:
            session.rollback()
        raise
    finally:
        session.close()


def get_session() -> Session:
    """
    Get a new database session.
    Caller is responsible for closing the session.
    
    For most cases, prefer get_db_session() context manager.
    """
    return SessionLocal()


