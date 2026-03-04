"""
Main entry point for the Telegram bot.
Initializes the bot, database, and scheduler.
"""
import os
import sys
import logging
import asyncio
from typing import Optional

from telegram.ext import Application
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from bot.database import init_db
from bot.handlers import register_handlers
from bot.scheduler import get_scheduler

# Configure logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Reduce noise from third-party libraries
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("apscheduler").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


def validate_config() -> bool:
    """
    Validate required configuration.
    
    Returns:
        True if config is valid
    """
    required_vars = ["TELEGRAM_BOT_TOKEN", "GROK_API_KEY"]
    missing = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        logger.error(f"Missing required environment variables: {', '.join(missing)}")
        return False
    
    return True


async def post_init(application: Application) -> None:
    """
    Post-initialization hook.
    Called after the application is initialized but before it starts polling.
    """
    logger.info("Bot initialized successfully")


async def post_shutdown(application: Application) -> None:
    """
    Post-shutdown hook.
    Called after the application has stopped.
    """
    logger.info("Bot shutdown complete")


def main() -> None:
    """
    Main function to run the bot.
    """
    logger.info("Starting Vectra AI Bot...")
    
    # Validate configuration
    if not validate_config():
        logger.error("Configuration validation failed. Exiting.")
        sys.exit(1)
    
    # Get bot token
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    # Initialize database
    logger.info("Initializing database...")
    try:
        init_db()
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        sys.exit(1)
    
    # Create application
    logger.info("Creating Telegram application...")
    application = (
        Application.builder()
        .token(bot_token)
        .connect_timeout(30.0)  # Time to establish connection (seconds)
        .read_timeout(30.0)     # Time to read response from Telegram API (seconds)
        .write_timeout(30.0)    # Time to send request to Telegram API (seconds)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )
    
    # Register handlers
    register_handlers(application)
    
    # Initialize and start scheduler
    logger.info("Starting message scheduler...")
    scheduler = get_scheduler(bot_token)
    scheduler.start()
    
    # Run the bot
    logger.info("Starting bot polling...")
    try:
        application.run_polling(
            allowed_updates=["message"],
            drop_pending_updates=True  # Don't process old messages on restart
        )
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"Bot error: {e}", exc_info=True)
    finally:
        # Stop scheduler
        scheduler.stop()
        logger.info("Bot stopped")


if __name__ == "__main__":
    main()


