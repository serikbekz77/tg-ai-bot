"""
SQLAlchemy models for the Telegram bot.
Defines User, UserAnswer, and ScheduledMessage tables.
"""
import enum
from datetime import datetime
from typing import Optional, Dict, Any, List

from sqlalchemy import (
    BigInteger, Integer, String, Text, DateTime, Boolean, 
    Enum, ForeignKey, JSON, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from bot.database import Base


class UserState(enum.Enum):
    """User state enum for tracking onboarding progress."""
    LANGUAGE_SELECTION = "language_selection"
    ONBOARDING = "onboarding"
    ACTIVE = "active"
    INACTIVE = "inactive"


class UserLanguage(enum.Enum):
    """User language preference for bot responses."""
    KAZAKH = "kazakh"
    RUSSIAN = "russian"
    ENGLISH = "english"


class User(Base):
    """
    User model - stores Telegram user information and state.
    
    Each Telegram user has their own profile and onboarding progress.
    """
    __tablename__ = "users"
    
    # Primary key is Telegram user ID (unique per user)
    telegram_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    
    # User state tracking
    # Using native_enum=False to store as string (avoids enum value mismatches)
    state: Mapped[UserState] = mapped_column(
        Enum(UserState, native_enum=False, length=50),
        default=UserState.ONBOARDING,
        nullable=False
    )
    
    # Onboarding progress (0-9 for questions, 10 means completed)
    current_question_index: Mapped[int] = mapped_column(
        Integer, 
        default=0,
        nullable=False
    )
    
    # Username for display (optional, from Telegram)
    username: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Language preference for bot responses (Kazakh, Russian, English)
    # Using native_enum=False to store as string (avoids enum value mismatches)
    language: Mapped[Optional[UserLanguage]] = mapped_column(
        Enum(UserLanguage, native_enum=False, length=20),
        nullable=True
    )
    
    # Generated user profile (JSON blob)
    # Contains: personality_traits, goals, pain_points, communication_tone
    profile: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow,
        nullable=False
    )
    last_message_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    answers: Mapped[List["UserAnswer"]] = relationship(
        "UserAnswer", 
        back_populates="user",
        cascade="all, delete-orphan"
    )
    scheduled_messages: Mapped[List["ScheduledMessage"]] = relationship(
        "ScheduledMessage",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<User(telegram_id={self.telegram_id}, state={self.state.value})>"
    
    @property
    def is_onboarding(self) -> bool:
        return self.state == UserState.ONBOARDING
    
    @property
    def is_language_selection(self) -> bool:
        return self.state == UserState.LANGUAGE_SELECTION
    
    @property
    def is_active(self) -> bool:
        return self.state == UserState.ACTIVE
    
    @property
    def onboarding_complete(self) -> bool:
        return self.current_question_index >= 10


class UserAnswer(Base):
    """
    Stores individual answers to onboarding questions.
    Each user has up to 10 answers (one per question).
    """
    __tablename__ = "user_answers"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign key to user
    user_id: Mapped[int] = mapped_column(
        BigInteger, 
        ForeignKey("users.telegram_id", ondelete="CASCADE"),
        nullable=False
    )
    
    # Question index (0-9)
    question_index: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # User's answer text
    answer_text: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow,
        nullable=False
    )
    
    # Relationship back to user
    user: Mapped["User"] = relationship("User", back_populates="answers")
    
    # Ensure unique answer per question per user
    __table_args__ = (
        Index("idx_user_question", "user_id", "question_index", unique=True),
    )
    
    def __repr__(self) -> str:
        return f"<UserAnswer(user_id={self.user_id}, q={self.question_index})>"


class ScheduledMessage(Base):
    """
    Stores scheduled proactive messages.
    The scheduler checks this table to send messages at the right time.
    """
    __tablename__ = "scheduled_messages"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign key to user
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.telegram_id", ondelete="CASCADE"),
        nullable=False
    )
    
    # When to send the message (UTC)
    scheduled_for: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    # Type/context of message for LLM generation
    # Examples: "morning_greeting", "afternoon_checkin", "evening_chat", "day_1_checkin"
    message_type: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Day number since onboarding (for context)
    day_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    
    # Whether the message has been sent
    sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Actual message content (filled when sent)
    message_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow,
        nullable=False
    )
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationship back to user
    user: Mapped["User"] = relationship("User", back_populates="scheduled_messages")
    
    # Index for efficient scheduler queries
    __table_args__ = (
        Index("idx_scheduled_pending", "scheduled_for", "sent"),
    )
    
    def __repr__(self) -> str:
        return f"<ScheduledMessage(id={self.id}, user_id={self.user_id}, type={self.message_type}, sent={self.sent})>"



