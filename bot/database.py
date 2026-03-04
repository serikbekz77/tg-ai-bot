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


def migrate_db() -> None:
    """
    Run database migrations to add new columns/tables.
    This handles schema changes for existing databases.
    """
    from sqlalchemy import text, inspect
    
    try:
        inspector = inspect(engine)
        
        # Check if users table exists
        if 'users' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('users')]
            
            # Migration: Add language column if it doesn't exist
            if 'language' not in columns:
                logger.info("Adding 'language' column to users table...")
                with engine.begin() as conn:
                    # Add as VARCHAR (we're using native_enum=False now)
                    conn.execute(text("ALTER TABLE users ADD COLUMN language VARCHAR(20)"))
                logger.info("Successfully added 'language' column")
            
            # Migration: Convert state column from enum to VARCHAR if needed
            # Check if state column is using enum type
            try:
                state_col = next((col for col in inspector.get_columns('users') if col['name'] == 'state'), None)
                if state_col and 'userstate' in str(state_col.get('type', '')).lower():
                    logger.info("Converting 'state' column from enum to VARCHAR...")
                    with engine.begin() as conn:
                        # Convert enum to VARCHAR
                        conn.execute(text("ALTER TABLE users ALTER COLUMN state TYPE VARCHAR(50) USING state::text"))
                    logger.info("Successfully converted 'state' column to VARCHAR")
            except Exception as e:
                logger.debug(f"State column migration check: {e}")
            
            # Migration: Add LANGUAGE_SELECTION to userstate enum if needed
            try:
                with engine.begin() as conn:
                    # Check if userstate enum type exists
                    type_exists = conn.execute(text("""
                        SELECT EXISTS (
                            SELECT 1 FROM pg_type WHERE typname = 'userstate'
                        );
                    """)).scalar()
                    
                    if type_exists:
                        # Check if language_selection exists in enum
                        result = conn.execute(text("""
                            SELECT EXISTS (
                                SELECT 1 FROM pg_enum 
                                WHERE enumlabel = 'language_selection' 
                                AND enumtypid = (SELECT oid FROM pg_type WHERE typname = 'userstate')
                            ) as exists;
                        """))
                        exists = result.scalar()
                        
                        if not exists:
                            logger.info("Adding 'language_selection' to userstate enum...")
                            try:
                                conn.execute(text("ALTER TYPE userstate ADD VALUE 'language_selection'"))
                                logger.info("Successfully added 'language_selection' to enum")
                            except Exception as enum_error:
                                logger.error(f"Failed to add enum value: {enum_error}")
                                raise
                    else:
                        logger.debug("userstate enum doesn't exist yet, will be created by create_all")
            except Exception as e:
                # Log the error but don't fail - enum might be created by create_all
                logger.warning(f"Enum migration check failed: {e}")
    except Exception as e:
        logger.warning(f"Migration check failed (this is okay if tables don't exist yet): {e}")


def init_db() -> None:
    """
    Initialize database tables.
    Called on application startup.
    """
    from bot.models import User, UserAnswer, ScheduledMessage  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized")
    
    # Run migrations for existing databases
    migrate_db()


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


