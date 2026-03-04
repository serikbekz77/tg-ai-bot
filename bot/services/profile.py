"""
Profile generation service.
Collects onboarding answers and generates user profile via LLM.
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Tuple
import random

from sqlalchemy.orm import Session

from bot.models import User, UserAnswer, UserState, ScheduledMessage
from bot.config.questions import ONBOARDING_QUESTIONS
from bot.services.llm_client import get_llm_client

logger = logging.getLogger(__name__)


class ProfileService:
    """
    Handles user profile generation from onboarding answers.
    Uses LLM to create structured personality profiles.
    """
    
    def __init__(self, session: Session):
        self.session = session
        self.llm_client = get_llm_client()
    
    def get_user_answers(self, user: User) -> List[Tuple[str, str]]:
        """
        Get all onboarding answers for a user.
        
        Args:
            user: User object
        
        Returns:
            List of (question, answer) tuples
        """
        answers = (
            self.session.query(UserAnswer)
            .filter_by(user_id=user.telegram_id)
            .order_by(UserAnswer.question_index)
            .all()
        )
        
        # Get user's language preference (default to English)
        language = user.language.value if user.language else "english"
        
        result = []
        for answer in answers:
            question_data = ONBOARDING_QUESTIONS[answer.question_index]
            # Get question text in user's language, fallback to English
            question = question_data.get(language, question_data.get("english", ""))
            result.append((question, answer.answer_text))
        
        return result
    
    def generate_profile(self, user: User) -> Optional[Dict[str, Any]]:
        """
        Generate a user profile from their onboarding answers.
        
        Args:
            user: User object
        
        Returns:
            Profile dict or None on failure
        """
        answers = self.get_user_answers(user)
        
        if len(answers) < 10:
            logger.warning(f"User {user.telegram_id} has only {len(answers)} answers")
            # Still try to generate with what we have
        
        if not answers:
            logger.error(f"No answers found for user {user.telegram_id}")
            return None
        
        profile = self.llm_client.generate_profile(answers)
        
        if profile:
            logger.info(f"Generated profile for user {user.telegram_id}")
        else:
            logger.error(f"Failed to generate profile for user {user.telegram_id}")
        
        return profile
    
    def save_profile(self, user: User, profile: Dict[str, Any]) -> None:
        """
        Save profile to user record and update state.
        
        Args:
            user: User object
            profile: Profile dict
        """
        user.profile = profile
        user.state = UserState.ACTIVE
        user.last_message_at = datetime.utcnow()
        
        logger.info(f"Saved profile and activated user {user.telegram_id}")
    
    def complete_onboarding(self, user: User) -> Optional[Dict[str, Any]]:
        """
        Complete the onboarding process for a user.
        Generates profile, saves it, schedules future messages.
        
        Args:
            user: User object
        
        Returns:
            Generated profile or None on failure
        """
        profile = self.generate_profile(user)
        
        if not profile:
            # Fallback profile if LLM fails
            profile = self._create_fallback_profile(user)
        
        self.save_profile(user, profile)
        self.schedule_initial_messages(user)
        
        return profile
    
    def _create_fallback_profile(self, user: User) -> Dict[str, Any]:
        """
        Create a basic fallback profile if LLM fails.
        """
        return {
            "personality_traits": ["friendly", "curious"],
            "goals": ["personal growth"],
            "pain_points": ["unknown"],
            "communication_tone": "casual and friendly",
            "interests": ["various"],
            "schedule_type": "flexible"
        }
    
    def schedule_initial_messages(self, user: User, days: int = 14) -> None:
        """
        Schedule proactive messages for the next N days.
        Creates 3-4 messages per day at varied times.
        
        Args:
            user: User object
            days: Number of days to schedule (default 14)
        """
        now = datetime.utcnow()
        
        # Message types for different times of day
        morning_types = ["morning_greeting", "motivation", "monday_energy"]
        afternoon_types = ["afternoon_checkin", "interest_chat", "midweek_check"]
        evening_types = ["evening_chat", "random_thought", "weekend_vibes"]
        
        messages_created = 0
        
        for day in range(1, days + 1):
            day_date = now + timedelta(days=day)
            day_of_week = day_date.weekday()  # 0=Monday, 6=Sunday
            
            # Determine number of messages (3-4 per day)
            num_messages = random.randint(3, 4)
            
            # Morning message (8-10 AM)
            morning_time = day_date.replace(
                hour=random.randint(8, 10),
                minute=random.randint(0, 59),
                second=0,
                microsecond=0
            )
            morning_type = random.choice(morning_types)
            if day_of_week == 0:  # Monday
                morning_type = "monday_energy"
            
            self._create_scheduled_message(user, morning_time, morning_type, day)
            messages_created += 1
            
            # Afternoon message (1-4 PM)
            afternoon_time = day_date.replace(
                hour=random.randint(13, 16),
                minute=random.randint(0, 59),
                second=0,
                microsecond=0
            )
            afternoon_type = random.choice(afternoon_types)
            if day_of_week == 2:  # Wednesday
                afternoon_type = "midweek_check"
            
            self._create_scheduled_message(user, afternoon_time, afternoon_type, day)
            messages_created += 1
            
            # Evening message (6-9 PM)
            evening_time = day_date.replace(
                hour=random.randint(18, 21),
                minute=random.randint(0, 59),
                second=0,
                microsecond=0
            )
            evening_type = random.choice(evening_types)
            if day_of_week >= 5:  # Weekend
                evening_type = "weekend_vibes"
            
            self._create_scheduled_message(user, evening_time, evening_type, day)
            messages_created += 1
            
            # Extra message on some days (random time)
            if num_messages == 4:
                extra_time = day_date.replace(
                    hour=random.randint(10, 17),
                    minute=random.randint(0, 59),
                    second=0,
                    microsecond=0
                )
                extra_type = random.choice(["interest_chat", "random_thought", "motivation"])
                self._create_scheduled_message(user, extra_time, extra_type, day)
                messages_created += 1
        
        logger.info(f"Scheduled {messages_created} messages for user {user.telegram_id}")
    
    def _create_scheduled_message(
        self, 
        user: User, 
        scheduled_for: datetime,
        message_type: str,
        day_number: int
    ) -> ScheduledMessage:
        """
        Create a scheduled message entry.
        """
        message = ScheduledMessage(
            user_id=user.telegram_id,
            scheduled_for=scheduled_for,
            message_type=message_type,
            day_number=day_number,
            sent=False
        )
        self.session.add(message)
        return message
    
    def get_user_profile(self, user: User) -> Optional[Dict[str, Any]]:
        """Get user's profile if it exists."""
        return user.profile if user else None



