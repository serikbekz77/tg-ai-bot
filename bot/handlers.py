"""
Telegram bot handlers.
Handles commands and messages with state-aware routing.
"""
import logging
import asyncio
from datetime import datetime
from typing import Optional

from telegram import Update
from telegram.error import TimedOut, NetworkError
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
    Application
)

from bot.database import get_db_session
from bot.models import User, UserState, UserLanguage
from bot.services.onboarding import OnboardingService
from bot.services.profile import ProfileService
from bot.services.message_generator import MessageGenerator
from bot.config.questions import get_question_text, LANGUAGE_SELECTION_MESSAGE

logger = logging.getLogger(__name__)


async def send_message_with_retry(
    update: Update, 
    text: str, 
    max_retries: int = 3
) -> bool:
    """
    Send a message with retry logic for timeouts.
    
    Args:
        update: Telegram update object
        text: Message text to send
        max_retries: Maximum number of retry attempts
    
    Returns:
        True if sent successfully, False otherwise
    """
    for attempt in range(max_retries):
        try:
            await update.message.reply_text(text)
            return True
        except (TimedOut, NetworkError) as e:
            if attempt < max_retries - 1:
                logger.warning(f"Send attempt {attempt + 1} failed, retrying: {e}")
                await asyncio.sleep(1)  # Brief delay before retry
            else:
                logger.error(f"Failed to send message after {max_retries} attempts: {e}")
                return False
    return False


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /start command.
    Begins onboarding for new users or welcomes back existing users.
    """
    user_data = update.effective_user
    telegram_id = user_data.id
    username = user_data.username
    first_name = user_data.first_name
    
    with get_db_session() as session:
        onboarding = OnboardingService(session)
        user, is_new = onboarding.get_or_create_user(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name
        )
        
        if is_new:
            # New user - start with language selection
            await update.message.reply_text(LANGUAGE_SELECTION_MESSAGE)
            logger.info(f"Started language selection for new user {telegram_id}")
        
        elif user.is_language_selection or (user.language is None):
            # User needs to select language
            await update.message.reply_text(LANGUAGE_SELECTION_MESSAGE)
            logger.info(f"Prompted language selection for user {telegram_id}")
        
        elif user.is_onboarding:
            # User was in the middle of onboarding
            current_question = onboarding.get_current_question(user)
            if current_question:
                await update.message.reply_text(
                    f"Hey, welcome back! Let's pick up where we left off 😊\n\n{current_question}"
                )
            else:
                # Edge case: onboarding complete but state not updated
                profile_service = ProfileService(session)
                profile_service.complete_onboarding(user)
                await update.message.reply_text(
                    "Welcome back! I've got everything I need. Let's chat! 🎉"
                )
        
        elif user.is_active:
            # Already onboarded user
            display_name = first_name or username or "friend"
            await update.message.reply_text(
                f"Hey {display_name}! Good to see you again! 👋\n\n"
                "We already know each other - just send me a message anytime you want to chat!"
            )
            logger.info(f"Existing user {telegram_id} sent /start")
        
        else:
            # Inactive user - could reactivate
            await update.message.reply_text(
                "Hey! It's been a while. Good to see you back! Send me a message anytime. 😊"
            )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle regular text messages.
    Routes based on user state (onboarding vs active).
    """
    if not update.message or not update.message.text:
        return
    
    user_data = update.effective_user
    telegram_id = user_data.id
    message_text = update.message.text.strip()
    
    # Ignore commands (they have their own handlers)
    if message_text.startswith('/'):
        return
    
    with get_db_session() as session:
        onboarding = OnboardingService(session)
        user = onboarding.get_user_by_telegram_id(telegram_id)
        
        if not user:
            # User hasn't started yet - prompt them
            await update.message.reply_text(
                "Hey there! Send /start to begin our conversation! 😊"
            )
            return
        
        # Update last message timestamp
        user.last_message_at = datetime.utcnow()
        
        if user.is_language_selection or (user.language is None):
            await handle_language_selection(update, session, user, message_text)
        
        elif user.is_onboarding:
            await handle_onboarding_answer(update, session, user, message_text)
        
        elif user.is_active:
            await handle_active_user_message(update, session, user, message_text)
        
        else:
            # Inactive user sending a message - could reactivate
            await update.message.reply_text(
                "Hey! Good to hear from you again! Send /start if you want to reconnect. 🙂"
            )


async def handle_language_selection(
    update: Update,
    session,
    user: User,
    message_text: str
) -> None:
    """
    Handle user's language selection.
    Validates choice and transitions to onboarding.
    """
    onboarding = OnboardingService(session)
    
    # Try to set language
    language = onboarding.set_language(user, message_text)
    
    if language is None:
        # Invalid choice - ask again
        await send_message_with_retry(
            update,
            "Пожалуйста, выберите язык, отправив 1, 2 или 3:\n"
            "Please choose a language by sending 1, 2, or 3:\n"
            "Тілді таңдау үшін 1, 2 немесе 3 жіберіңіз:\n\n"
            "1. Қазақша / Kazakh\n"
            "2. Русский / Russian\n"
            "3. English"
        )
        return
    
    # Language selected - get first question in selected language
    # For now, questions are in English, but we'll translate them via LLM if needed
    # Or we can add multilingual questions later
    first_question = get_question_text(0)
    
    # Send confirmation and first question
    confirmation_messages = {
        UserLanguage.KAZAKH: "Таңдаған тіліңіз: Қазақша. Енді сізбен танысайық! 😊",
        UserLanguage.RUSSIAN: "Выбранный язык: Русский. Теперь давайте познакомимся! 😊",
        UserLanguage.ENGLISH: "Selected language: English. Now let's get to know each other! 😊"
    }
    
    confirmation = confirmation_messages.get(language, "Great! Let's get started! 😊")
    await send_message_with_retry(update, confirmation)
    await asyncio.sleep(0.5)  # Small delay
    await send_message_with_retry(update, first_question)
    
    logger.info(f"User {user.telegram_id} selected language: {language.value}")


async def handle_onboarding_answer(
    update: Update, 
    session, 
    user: User, 
    answer_text: str
) -> None:
    """
    Handle user's answer during onboarding.
    Stores answer and asks next question or completes onboarding.
    """
    onboarding = OnboardingService(session)
    
    # Process the answer and get next step
    next_content, is_complete = onboarding.process_answer(user, answer_text)
    
    if next_content is None:
        # Something went wrong
        logger.error(f"Failed to process answer for user {user.telegram_id}")
        await send_message_with_retry(
            update,
            "Oops, something went wrong on my end. Could you try that again?"
        )
        return
    
    if is_complete:
        # Onboarding finished - generate profile
        profile_service = ProfileService(session)
        profile = profile_service.complete_onboarding(user)
        
        # Send completion message with retry
        await send_message_with_retry(update, next_content)
        
        # Generate and send first proactive message
        if profile:
            message_generator = MessageGenerator(session)
            first_message = message_generator.generate_first_message(user)
            if first_message:
                await asyncio.sleep(1)  # Small delay for natural feel
                await send_message_with_retry(update, first_message)
        
        logger.info(f"Completed onboarding for user {user.telegram_id}")
    
    else:
        # Send next question with retry
        await send_message_with_retry(update, next_content)


async def handle_active_user_message(
    update: Update,
    session,
    user: User,
    message_text: str
) -> None:
    """
    Handle message from an active (onboarded) user.
    Generates a contextual response using LLM.
    """
    message_generator = MessageGenerator(session)
    
    # Get last bot message for context
    last_bot_message = message_generator.get_last_bot_message(user)
    
    # Generate response
    response = message_generator.generate_response(
        user=user,
        user_message=message_text,
        last_bot_message=last_bot_message
    )
    
    if response:
        success = await send_message_with_retry(update, response)
        if success:
            logger.info(f"Sent response to active user {user.telegram_id}")
        else:
            logger.warning(f"Failed to send response to user {user.telegram_id} after retries")
    else:
        # Fallback if LLM fails
        await send_message_with_retry(
            update,
            "Sorry, I got a bit distracted there. What were you saying? 🤔"
        )
        logger.warning(f"Failed to generate response for user {user.telegram_id}")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    await update.message.reply_text(
        "Hey! I'm just here to chat and check in on you.\n\n"
        "Commands:\n"
        "/start - Start or restart our conversation\n"
        "/help - Show this message\n\n"
        "Otherwise, just send me a message anytime! 💬"
    )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors in the bot."""
    from telegram.error import Conflict, NetworkError, TimedOut
    
    # Don't log or respond to common network/conflict errors
    if isinstance(context.error, (Conflict, NetworkError, TimedOut)):
        logger.warning(f"Network/Conflict error (usually harmless): {context.error}")
        return
    
    logger.error(f"Error handling update: {context.error}", exc_info=context.error)
    
    # Only send error message for actual handler errors, not network issues
    if update and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "Oops, something went wrong on my end. Try again in a bit! 🙈"
            )
        except Exception:
            pass  # Don't fail on error message failure


def register_handlers(application: Application) -> None:
    """
    Register all handlers with the application.
    
    Args:
        application: Telegram Application instance
    """
    # Command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Message handler for text messages (excluding commands)
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )
    
    # Error handler
    application.add_error_handler(error_handler)
    
    logger.info("Registered all handlers")


