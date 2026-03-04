"""
Onboarding service - manages the 10-question onboarding flow.
Handles state transitions, answer storage, and question delivery.
"""
import logging
from datetime import datetime
from typing import Optional, Tuple

from sqlalchemy.orm import Session

from bot.models import User, UserAnswer, UserState, UserLanguage
from bot.config.questions import (
    get_question_text, 
    get_total_questions,
    get_onboarding_complete_message
)

logger = logging.getLogger(__name__)


class OnboardingService:
    """
    Manages the onboarding flow for users.
    Tracks progress through 10 questions and stores answers.
    """
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_or_create_user(
        self, 
        telegram_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None
    ) -> Tuple[User, bool]:
        """
        Get existing user or create new one.
        
        Args:
            telegram_id: Telegram user ID
            username: Telegram username (optional)
            first_name: User's first name (optional)
        
        Returns:
            Tuple of (User, is_new)
        """
        user = self.session.query(User).filter_by(telegram_id=telegram_id).first()
        
        if user:
            # Update last seen
            user.last_message_at = datetime.utcnow()
            # Update name/username if provided
            if username:
                user.username = username
            if first_name:
                user.first_name = first_name
            return user, False
        
        # Create new user - start with language selection
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            state=UserState.LANGUAGE_SELECTION,
            current_question_index=0,
            last_message_at=datetime.utcnow()
        )
        self.session.add(user)
        self.session.flush()  # Get ID without committing
        
        logger.info(f"Created new user: {telegram_id}")
        return user, True
    
    def get_current_question(self, user: User) -> Optional[str]:
        """
        Get the current question for a user in onboarding.
        
        Args:
            user: User object
        
        Returns:
            Question text or None if onboarding complete
        """
        if not user.is_onboarding:
            return None
        
        # Get user's language preference
        language = user.language.value if user.language else "english"
        return get_question_text(user.current_question_index, language)
    
    def store_answer(self, user: User, answer_text: str) -> bool:
        """
        Store user's answer to current question.
        
        Args:
            user: User object
            answer_text: User's answer
        
        Returns:
            True if stored successfully
        """
        if not user.is_onboarding:
            logger.warning(f"User {user.telegram_id} not in onboarding state")
            return False
        
        if user.current_question_index >= get_total_questions():
            logger.warning(f"User {user.telegram_id} has no more questions")
            return False
        
        # Check if answer already exists (shouldn't happen, but just in case)
        existing = self.session.query(UserAnswer).filter_by(
            user_id=user.telegram_id,
            question_index=user.current_question_index
        ).first()
        
        if existing:
            existing.answer_text = answer_text
            logger.info(f"Updated answer for user {user.telegram_id}, q{user.current_question_index}")
        else:
            answer = UserAnswer(
                user_id=user.telegram_id,
                question_index=user.current_question_index,
                answer_text=answer_text
            )
            self.session.add(answer)
            logger.info(f"Stored answer for user {user.telegram_id}, q{user.current_question_index}")
        
        return True
    
    def advance_question(self, user: User) -> bool:
        """
        Move to next question.
        
        Args:
            user: User object
        
        Returns:
            True if there are more questions, False if onboarding complete
        """
        user.current_question_index += 1
        user.last_message_at = datetime.utcnow()
        
        if user.current_question_index >= get_total_questions():
            logger.info(f"User {user.telegram_id} completed onboarding questions")
            return False
        
        return True
    
    def process_answer(self, user: User, answer_text: str) -> Tuple[Optional[str], bool]:
        """
        Process user's answer and return next question or completion status.
        
        Args:
            user: User object
            answer_text: User's answer
        
        Returns:
            Tuple of (next_question_or_completion_message, is_complete)
        """
        # Store the answer
        if not self.store_answer(user, answer_text):
            return None, False
        
        # Advance to next question
        has_more = self.advance_question(user)
        
        if has_more:
            next_question = self.get_current_question(user)
            return next_question, False
        else:
            # Onboarding complete - return completion message in user's language
            language = user.language.value if user.language else "english"
            completion_message = get_onboarding_complete_message(language)
            return completion_message, True
    
    def is_user_onboarding(self, user: User) -> bool:
        """Check if user is in onboarding state."""
        return user.is_onboarding
    
    def is_user_active(self, user: User) -> bool:
        """Check if user is in active state (completed onboarding)."""
        return user.is_active
    
    def needs_language_selection(self, user: User) -> bool:
        """Check if user needs to select language."""
        return user.state == UserState.LANGUAGE_SELECTION or user.language is None
    
    def set_language(self, user: User, language_choice: str) -> Optional[UserLanguage]:
        """
        Set user's language preference and transition to onboarding.
        
        Args:
            user: User object
            language_choice: User's language choice (1, 2, 3, or language name)
        
        Returns:
            UserLanguage enum if successful, None if invalid choice
        """
        # Parse language choice
        language_map = {
            "1": UserLanguage.KAZAKH,
            "2": UserLanguage.RUSSIAN,
            "3": UserLanguage.ENGLISH,
            "kazakh": UserLanguage.KAZAKH,
            "russian": UserLanguage.RUSSIAN,
            "english": UserLanguage.ENGLISH,
            "қазақ": UserLanguage.KAZAKH,
            "казахский": UserLanguage.KAZAKH,
            "русский": UserLanguage.RUSSIAN,
            "английский": UserLanguage.ENGLISH,
        }
        
        choice_lower = language_choice.strip().lower()
        language = language_map.get(choice_lower)
        
        if not language:
            return None
        
        # Set language and transition to onboarding
        user.language = language
        user.state = UserState.ONBOARDING
        user.current_question_index = 0
        user.last_message_at = datetime.utcnow()
        
        logger.info(f"User {user.telegram_id} selected language: {language.value}")
        return language
    
    def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by Telegram ID."""
        return self.session.query(User).filter_by(telegram_id=telegram_id).first()
    
    def reset_onboarding(self, user: User) -> None:
        """
        Reset user's onboarding progress (for debugging/admin).
        Deletes all answers and resets state.
        """
        # Delete existing answers
        self.session.query(UserAnswer).filter_by(user_id=user.telegram_id).delete()
        
        # Reset user state
        user.state = UserState.ONBOARDING
        user.current_question_index = 0
        user.profile = None
        
        logger.info(f"Reset onboarding for user {user.telegram_id}")



