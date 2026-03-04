# Vectra AI - Proactive Telegram Bot

A stateful, proactive Telegram bot that gets to know users through an onboarding conversation, builds personalized profiles, and initiates friendly check-ins throughout the day.

## Features

- **Language Selection**: Users choose their preferred response language (Kazakh, Russian, English) at the start
- **Multilingual Understanding**: Bot understands user input in any language but responds in the selected language
- **Personalized Onboarding**: 10-question conversational flow to understand each user
- **AI-Powered Profile Generation**: Uses Grok-3 to create detailed personality profiles
- **Proactive Messaging**: Bot initiates conversations 3-4 times daily like a friend
- **Contextual Responses**: Responds to user messages based on their personality profile
- **Human-like Conversations**: Witty, warm, and genuine communication style
- **Scalable Architecture**: PostgreSQL-backed, stateless design for thousands of users

## Tech Stack

- **Python 3.11+**
- **python-telegram-bot** - Telegram Bot API
- **PostgreSQL** - Persistent storage
- **SQLAlchemy** - ORM
- **APScheduler** - Background task scheduling
- **Grok-3 API** - LLM for profile and message generation
- **Docker** - Containerized deployment

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Telegram Bot Token (get from [@BotFather](https://t.me/BotFather))
- Grok API Key (get from [x.ai](https://x.ai))

### Setup

1. **Clone and configure**:
   ```bash
   cd Vectra-ai
   cp env.example .env
   ```

2. **Edit `.env`** with your credentials:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   GROK_API_KEY=your_grok_api_key_here
   ```

3. **Start the bot**:
   ```bash
   docker-compose up -d
   ```

4. **View logs**:
   ```bash
   docker-compose logs -f bot
   ```

5. **Stop the bot**:
   ```bash
   docker-compose down
   ```

## Local Development

### Without Docker

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   .\venv\Scripts\activate  # Windows
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL** (or use Docker for just the database):
   ```bash
   docker-compose up -d db
   ```

4. **Configure environment**:
   ```bash
   cp env.example .env
   # Edit .env with your values
   ```

5. **Run the bot**:
   ```bash
   python -m bot.main
   ```

## Project Structure

```
Vectra-ai/
├── bot/
│   ├── __init__.py
│   ├── main.py                 # Entry point
│   ├── handlers.py             # Telegram handlers
│   ├── scheduler.py            # Background scheduler
│   ├── models.py               # Database models
│   ├── database.py             # DB connection
│   ├── config/
│   │   ├── questions.py        # Onboarding questions
│   │   └── prompts.py          # LLM prompts
│   └── services/
│       ├── onboarding.py       # Onboarding flow
│       ├── profile.py          # Profile generation
│       ├── message_generator.py # Message creation
│       └── llm_client.py       # Grok API client
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
├── env.example
├── README.md
└── FEATURES.md
```

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `TELEGRAM_BOT_TOKEN` | Telegram bot token from BotFather | Yes |
| `GROK_API_KEY` | Grok-3 API key | Yes |
| `GROK_API_URL` | Grok API endpoint | No (default: x.ai) |
| `DATABASE_URL` | PostgreSQL connection string | No (default for Docker) |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, etc.) | No (default: INFO) |
| `SCHEDULER_CHECK_INTERVAL_MINUTES` | How often to check for scheduled messages | No (default: 5) |

## How It Works

### 1. Language Selection & Onboarding Flow

When a user sends `/start`:
1. **Language Selection**: Bot prompts user to choose response language (Kazakh, Russian, or English)
2. User selects language by sending 1, 2, or 3 (or language name)
3. Bot asks 10 conversational questions about the user (in selected language)
4. Answers are stored in the database
5. After question 10, LLM generates a structured profile
6. User is marked as ACTIVE and receives first proactive message

**Note**: The bot understands user input in ANY language, but always responds in the user's selected language.

### 2. Profile Generation

The LLM creates a profile containing:
- `personality_traits` - Key personality characteristics
- `goals` - User's aspirations
- `pain_points` - Challenges they face
- `communication_tone` - Preferred communication style
- `interests` - Hobbies and interests
- `schedule_type` - Morning person or night owl

### 3. Proactive Messaging

- Scheduler runs every 5 minutes (configurable)
- Checks for scheduled messages that are due
- Generates personalized message using LLM + user profile
- Sends via Telegram and marks as sent

### 4. User Responses

When an active user sends a message:
- Bot generates contextual response using profile
- Matches user's communication style
- Maintains conversation naturally

## Database Schema

### Users
- `telegram_id` (PK) - Telegram user ID
- `state` - LANGUAGE_SELECTION, ONBOARDING, ACTIVE, or INACTIVE
- `language` - User's preferred response language (Kazakh, Russian, English)
- `current_question_index` - Progress through onboarding
- `profile` (JSONB) - Generated personality profile
- `created_at`, `last_message_at` - Timestamps

### UserAnswers
- `id` (PK)
- `user_id` (FK) - Reference to user
- `question_index` - Which question (0-9)
- `answer_text` - User's response

### ScheduledMessages
- `id` (PK)
- `user_id` (FK) - Reference to user
- `scheduled_for` - When to send
- `message_type` - Type of message (morning_greeting, etc.)
- `sent` - Whether message was sent
- `message_content` - Actual sent content

## Production Deployment

For production, use the production compose file:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

This adds:
- Resource limits
- Log rotation
- Stricter restart policies

## Extending the Bot

### Adding New Message Types

Edit `bot/config/prompts.py`:
```python
MESSAGE_TYPES = {
    "your_new_type": "Description for LLM context",
    # ...
}
```

### Modifying Onboarding Questions

Edit `bot/config/questions.py`:
```python
ONBOARDING_QUESTIONS = [
    {"index": 0, "text": "Your question here", "topic": "topic_name"},
    # ...
]
```

### Future Extensions (TODOs)

- [ ] Conversation history tracking (for RAG)
- [ ] Message queue system for high volume
- [ ] Analytics and metrics
- [ ] User feedback mechanism
- [ ] Admin commands for monitoring
- [ ] Rate limiting for LLM API
- [ ] Learn user active hours

## Troubleshooting

### Bot not responding
- Check logs: `docker-compose logs -f bot`
- Verify `TELEGRAM_BOT_TOKEN` is correct
- Ensure bot is not blocked by user

### LLM errors
- Verify `GROK_API_KEY` is valid
- Check API rate limits
- Bot will use fallback responses if LLM fails

### Database connection issues
- Ensure PostgreSQL is running: `docker-compose ps`
- Check `DATABASE_URL` format
- Wait for database health check to pass

## License

MIT License - see LICENSE file for details.



