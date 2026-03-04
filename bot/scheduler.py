"""
Background scheduler for proactive messages.
Checks scheduled messages and sends them at the right time.
"""
import os
import logging
import asyncio
from datetime import datetime
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from telegram import Bot
from telegram.error import TelegramError

from bot.database import get_db_session
from bot.models import User, ScheduledMessage
from bot.services.message_generator import MessageGenerator

logger = logging.getLogger(__name__)


class MessageScheduler:
    """
    Background scheduler that sends proactive messages.
    Runs periodically to check for due messages.
    """
    
    def __init__(self, bot_token: str):
        """
        Initialize the scheduler.
        
        Args:
            bot_token: Telegram bot token
        """
        self.bot = Bot(token=bot_token)
        self.scheduler = AsyncIOScheduler()
        
        # Check interval from env (default 5 minutes)
        self.check_interval = int(
            os.getenv("SCHEDULER_CHECK_INTERVAL_MINUTES", "5")
        )
        
        self._running = False
    
    async def process_scheduled_messages(self) -> None:
        """
        Check for and send due scheduled messages.
        Called periodically by the scheduler.
        """
        logger.debug("Checking for scheduled messages...")
        
        with get_db_session() as session:
            message_generator = MessageGenerator(session)
            pending_messages = message_generator.get_pending_scheduled_messages(limit=50)
            
            if not pending_messages:
                logger.debug("No pending messages found")
                return
            
            logger.info(f"Found {len(pending_messages)} pending messages")
            
            for scheduled_msg in pending_messages:
                await self._send_scheduled_message(session, message_generator, scheduled_msg)
    
    async def _send_scheduled_message(
        self,
        session,
        message_generator: MessageGenerator,
        scheduled_msg: ScheduledMessage
    ) -> bool:
        """
        Generate and send a single scheduled message.
        
        Args:
            session: Database session
            message_generator: MessageGenerator instance
            scheduled_msg: ScheduledMessage to send
        
        Returns:
            True if sent successfully
        """
        try:
            # Get the user
            user = session.query(User).filter_by(
                telegram_id=scheduled_msg.user_id
            ).first()
            
            if not user:
                logger.warning(f"User {scheduled_msg.user_id} not found for message {scheduled_msg.id}")
                scheduled_msg.sent = True  # Mark as sent to avoid retry
                return False
            
            if not user.profile:
                logger.warning(f"User {scheduled_msg.user_id} has no profile")
                scheduled_msg.sent = True
                return False
            
            # Generate the message content
            content = message_generator.generate_proactive_message(
                user=user,
                message_type=scheduled_msg.message_type,
                day_number=scheduled_msg.day_number
            )
            
            if not content:
                logger.error(f"Failed to generate message {scheduled_msg.id}")
                # Don't mark as sent - will retry next time
                return False
            
            # Send via Telegram
            await self.bot.send_message(
                chat_id=scheduled_msg.user_id,
                text=content
            )
            
            # Mark as sent
            message_generator.mark_message_sent(scheduled_msg, content)
            
            # Update user's last message timestamp
            user.last_message_at = datetime.utcnow()
            
            logger.info(
                f"Sent scheduled message {scheduled_msg.id} to user {scheduled_msg.user_id}: "
                f"{scheduled_msg.message_type}"
            )
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending message {scheduled_msg.id}: {e}")
            
            # If user blocked the bot, mark user as inactive
            if "bot was blocked" in str(e).lower() or "user is deactivated" in str(e).lower():
                user = session.query(User).filter_by(
                    telegram_id=scheduled_msg.user_id
                ).first()
                if user:
                    from bot.models import UserState
                    user.state = UserState.INACTIVE
                    logger.info(f"Marked user {scheduled_msg.user_id} as inactive")
                
                # Mark message as sent to stop retrying
                scheduled_msg.sent = True
            
            return False
            
        except Exception as e:
            logger.error(f"Error sending message {scheduled_msg.id}: {e}", exc_info=True)
            return False
    
    def start(self) -> None:
        """Start the scheduler."""
        if self._running:
            logger.warning("Scheduler already running")
            return
        
        # Add the job to check messages periodically
        self.scheduler.add_job(
            self.process_scheduled_messages,
            trigger=IntervalTrigger(minutes=self.check_interval),
            id="check_scheduled_messages",
            name="Check and send scheduled messages",
            replace_existing=True
        )
        
        self.scheduler.start()
        self._running = True
        
        logger.info(
            f"Started message scheduler (checking every {self.check_interval} minutes)"
        )
    
    def stop(self) -> None:
        """Stop the scheduler."""
        if not self._running:
            return
        
        self.scheduler.shutdown(wait=True)
        self._running = False
        
        logger.info("Stopped message scheduler")
    
    @property
    def is_running(self) -> bool:
        """Check if scheduler is running."""
        return self._running


# Global scheduler instance
_scheduler: Optional[MessageScheduler] = None


def get_scheduler(bot_token: str) -> MessageScheduler:
    """
    Get or create the singleton scheduler instance.
    
    Args:
        bot_token: Telegram bot token
    
    Returns:
        MessageScheduler instance
    """
    global _scheduler
    if _scheduler is None:
        _scheduler = MessageScheduler(bot_token)
    return _scheduler


async def run_scheduler_once(bot_token: str) -> None:
    """
    Run the scheduler check once (for testing/manual runs).
    
    Args:
        bot_token: Telegram bot token
    """
    scheduler = MessageScheduler(bot_token)
    await scheduler.process_scheduled_messages()



