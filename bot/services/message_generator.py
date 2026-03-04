"""
Message generation service.
Generates proactive and response messages using LLM.
"""
import logging
from datetime import datetime
from typing import Optional, Dict, Any

from sqlalchemy.orm import Session

from bot.models import User, ScheduledMessage
from bot.services.llm_client import get_llm_client
from bot.config.prompts import get_language_name

logger = logging.getLogger(__name__)


class MessageGenerator:
    """
    Generates personalized messages for users.
    Uses user profile and context for LLM calls.
    """
    
    def __init__(self, session: Session):
        self.session = session
        self.llm_client = get_llm_client()
    
    def _get_time_context(self, dt: Optional[datetime] = None) -> str:
        """
        Get time-of-day context string.
        
        Args:
            dt: Datetime to check (defaults to now)
        
        Returns:
            Time context string
        """
        if dt is None:
            dt = datetime.utcnow()
        
        hour = dt.hour
        
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"
    
    def _calculate_days_known(self, user: User) -> int:
        """
        Calculate how many days since user joined.
        
        Args:
            user: User object
        
        Returns:
            Number of days
        """
        if not user.created_at:
            return 1
        
        delta = datetime.utcnow() - user.created_at
        return max(1, delta.days + 1)
    
    def generate_proactive_message(
        self, 
        user: User,
        message_type: str,
        day_number: int
    ) -> Optional[str]:
        """
        Generate a proactive message for a user.
        
        Args:
            user: User object (must have profile)
            message_type: Type of message (e.g., "morning_greeting")
            day_number: Day number since onboarding
        
        Returns:
            Generated message or None on failure
        """
        if not user.profile:
            logger.warning(f"Cannot generate message - user {user.telegram_id} has no profile")
            return None
        
        time_context = self._get_time_context()
        response_language = get_language_name(user.language)
        
        message = self.llm_client.generate_proactive_message(
            profile=user.profile,
            message_type=message_type,
            day_number=day_number,
            time_context=time_context,
            response_language=response_language
        )
        
        if message:
            logger.info(f"Generated proactive message for user {user.telegram_id}: {message_type}")
        
        return message
    
    def generate_response(
        self,
        user: User,
        user_message: str,
        last_bot_message: Optional[str] = None
    ) -> Optional[str]:
        """
        Generate a response to a user's message.
        
        Args:
            user: User object
            user_message: What the user said
            last_bot_message: Bot's previous message (if any)
        
        Returns:
            Generated response or None on failure
        """
        if not user.profile:
            logger.warning(f"Cannot generate response - user {user.telegram_id} has no profile")
            return None
        
        days_known = self._calculate_days_known(user)
        response_language = get_language_name(user.language)
        
        response = self.llm_client.generate_response(
            profile=user.profile,
            user_message=user_message,
            last_bot_message=last_bot_message,
            days_known=days_known,
            response_language=response_language
        )
        
        if response:
            logger.info(f"Generated response for user {user.telegram_id}")
        
        return response
    
    def generate_first_message(self, user: User) -> Optional[str]:
        """
        Generate the first proactive message right after onboarding.
        
        Args:
            user: User object
        
        Returns:
            Generated message or None on failure
        """
        return self.generate_proactive_message(
            user=user,
            message_type="random_thought",
            day_number=1
        )
    
    def get_pending_scheduled_messages(self, limit: int = 100) -> list:
        """
        Get scheduled messages that are due to be sent.
        
        Args:
            limit: Maximum number of messages to return
        
        Returns:
            List of ScheduledMessage objects
        """
        now = datetime.utcnow()
        
        messages = (
            self.session.query(ScheduledMessage)
            .filter(
                ScheduledMessage.scheduled_for <= now,
                ScheduledMessage.sent == False  # noqa: E712
            )
            .order_by(ScheduledMessage.scheduled_for)
            .limit(limit)
            .all()
        )
        
        return messages
    
    def mark_message_sent(
        self, 
        scheduled_message: ScheduledMessage,
        content: str
    ) -> None:
        """
        Mark a scheduled message as sent.
        
        Args:
            scheduled_message: ScheduledMessage object
            content: The actual message content that was sent
        """
        scheduled_message.sent = True
        scheduled_message.sent_at = datetime.utcnow()
        scheduled_message.message_content = content
        
        logger.info(f"Marked message {scheduled_message.id} as sent")
    
    def get_last_bot_message(self, user: User) -> Optional[str]:
        """
        Get the last message the bot sent to a user.
        
        Args:
            user: User object
        
        Returns:
            Last message content or None
        """
        last_message = (
            self.session.query(ScheduledMessage)
            .filter(
                ScheduledMessage.user_id == user.telegram_id,
                ScheduledMessage.sent == True  # noqa: E712
            )
            .order_by(ScheduledMessage.sent_at.desc())
            .first()
        )
        
        return last_message.message_content if last_message else None



