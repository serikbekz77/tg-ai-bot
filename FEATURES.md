# Vectra AI Bot - Features Documentation

## Core Features

### 1. Language Selection

Before onboarding begins, users select their preferred language for bot responses.

**Flow:**
1. User sends `/start` command
2. Bot displays language selection prompt in multiple languages
3. User selects language by sending:
   - `1` or "Kazakh" / "Қазақша" for Kazakh
   - `2` or "Russian" / "Русский" for Russian
   - `3` or "English" for English
4. Bot confirms selection and proceeds to onboarding

**Behavior:**
- Bot understands user input in ANY language (Kazakh, Russian, English, or any other)
- Bot ALWAYS responds in the user's selected language
- Language preference is stored and used for all future interactions
- If user hasn't selected language, they're prompted again

### 2. Personalized Onboarding

The bot initiates a friendly, conversational onboarding process to understand each user.

**Flow:**
1. After language selection, bot asks 10 sequential questions in a casual, friendly tone
2. Each answer is stored in the database with the user's telegram ID
3. Questions cover: name/age, occupation, hobbies, relaxation preferences, goals, challenges, schedule, communication style, support preferences, and personality

**Questions Topics:**
| # | Topic | Purpose |
|---|-------|---------|
| 1 | Name & Age | Basic identity |
| 2 | Occupation | Work/study context |
| 3 | Hobbies | Interests for conversation |
| 4 | Relaxation | Lifestyle preferences |
| 5 | Goals | Aspirations for motivation |
| 6 | Challenges | Pain points to address |
| 7 | Schedule | Best times to message |
| 8 | Communication | Tone preferences |
| 9 | Support | What kind of friend to be |
| 10 | Personality | Self-described vibe |

**Behavior:**
- If user sends `/start` again while onboarding: resumes where they left off
- If user sends `/start` after completion: friendly message, no restart
- Unrelated messages during onboarding: ignored (no response)

### 3. AI Profile Generation

After onboarding, the bot generates a structured personality profile using Grok-3.

**Profile Structure:**
```json
{
  "personality_traits": ["creative", "ambitious", "introverted"],
  "goals": ["start a business", "learn guitar"],
  "pain_points": ["time management", "self-doubt"],
  "communication_tone": "casual and humorous",
  "interests": ["gaming", "cooking", "hiking"],
  "schedule_type": "night_owl"
}
```

**Process:**
1. Collect all 10 answers from database
2. Format into single LLM prompt
3. Call Grok-3 to generate structured JSON profile
4. Store profile in user record (JSONB column)
5. Update user state to ACTIVE
6. Schedule initial proactive messages

**Fallback:**
If LLM fails, a basic fallback profile is created to prevent blocking.

### 4. Proactive Messaging

The bot initiates conversations without user input, like a friend checking in.

**Schedule:**
- 3-4 messages per day per user
- Spread across morning (8-10 AM), afternoon (1-4 PM), evening (6-9 PM)
- Random variation in timing to feel natural
- Special types for Mondays (motivation) and Wednesdays (midweek check)

**Message Types:**
| Type | Context | When |
|------|---------|------|
| `morning_greeting` | Starting the day | Morning |
| `afternoon_checkin` | Casual check-in | Afternoon |
| `evening_chat` | Winding down | Evening |
| `motivation` | Encouraging about goals | Morning/Afternoon |
| `interest_chat` | About their hobbies | Any time |
| `random_thought` | Sharing observations | Any time |
| `weekend_vibes` | Relaxed weekend mood | Saturday/Sunday |
| `monday_energy` | Start of week | Monday morning |
| `midweek_check` | How's the week going | Wednesday |

**Generation:**
Each message is generated via LLM using:
- User's profile (compact JSON)
- Message type/context
- Day number since onboarding
- Current time context

### 5. Contextual Responses

When an active user responds to the bot, it generates contextual replies.

**Input to LLM:**
- User's profile
- Their message
- Last bot message (for context)
- Days known

**Response Characteristics:**
- Short (1-3 sentences)
- Matches user's communication tone
- References their interests naturally
- Never mentions AI, bots, or technology
- Redirects off-topic conversations gracefully

### 6. State Management

Each user has a tracked state stored in the database.

**States:**
| State | Description | Behavior |
|-------|-------------|----------|
| `LANGUAGE_SELECTION` | Choosing response language | Only process language selection |
| `ONBOARDING` | Answering questions | Only process as answers |
| `ACTIVE` | Completed onboarding | Full conversation mode |
| `INACTIVE` | Blocked bot/left | No messages sent |

**Transitions:**
- New user → LANGUAGE_SELECTION
- Language selected → ONBOARDING
- Complete Q10 → ACTIVE
- User blocks bot → INACTIVE
- User sends message while INACTIVE → Prompt to /start

### 7. Per-User Personalization

Every user has completely isolated data:
- Separate profile
- Own scheduled messages
- Individual conversation context
- Telegram ID as primary key

This enables:
- Thousands of concurrent users
- Personalized experience for each
- No data leakage between users

## Technical Features

### Background Scheduler

- Uses APScheduler with AsyncIOScheduler
- Runs every 5 minutes (configurable)
- Processes up to 50 messages per run
- Handles errors gracefully (retry on next run)
- Marks users as INACTIVE if they block the bot

### Database Design

**Optimizations:**
- Indexes on scheduled_for + sent for fast scheduler queries
- JSONB for flexible profile storage
- Cascade deletes for data cleanup
- Connection pooling for high load

### Error Handling

- LLM failures: fallback messages or profiles
- Telegram errors: logged, retried on next cycle
- Database errors: transaction rollback, logged
- User blocking: graceful state transition

### Logging

- Structured logging with timestamps
- Configurable log levels (DEBUG, INFO, etc.)
- Reduced noise from third-party libraries
- Docker log rotation in production

## API Reference

### Commands

| Command | Description |
|---------|-------------|
| `/start` | Begin onboarding or check status |
| `/help` | Show help message |

### Database Models

**User:**
```python
telegram_id: int        # Primary key
state: UserState        # LANGUAGE_SELECTION, ONBOARDING, ACTIVE, INACTIVE
language: UserLanguage  # KAZAKH, RUSSIAN, ENGLISH (nullable)
current_question_index: int
username: str           # Optional
first_name: str         # Optional
profile: dict           # JSONB, nullable
created_at: datetime
last_message_at: datetime
```

**UserAnswer:**
```python
id: int                 # Primary key
user_id: int            # Foreign key to User
question_index: int     # 0-9
answer_text: str
created_at: datetime
```

**ScheduledMessage:**
```python
id: int                 # Primary key
user_id: int            # Foreign key to User
scheduled_for: datetime
message_type: str       # e.g., "morning_greeting"
day_number: int         # Days since onboarding
sent: bool
message_content: str    # Nullable, filled when sent
created_at: datetime
sent_at: datetime       # Nullable
```

## Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | - | Bot token from BotFather |
| `GROK_API_KEY` | - | Grok-3 API key |
| `GROK_API_URL` | x.ai endpoint | API URL |
| `DATABASE_URL` | Docker default | PostgreSQL connection |
| `LOG_LEVEL` | INFO | Logging verbosity |
| `SCHEDULER_CHECK_INTERVAL_MINUTES` | 5 | Scheduler frequency |

## Extension Points

The codebase is designed for future extension:

1. **Conversation History**: Add message tracking table for RAG
2. **Message Queue**: Add Redis/RabbitMQ for high-volume processing
3. **Analytics**: Add metrics collection on user engagement
4. **Admin Panel**: Add web UI for monitoring and management
5. **User Preferences**: Allow users to set quiet hours or change language
6. **Media Messages**: Support images, voice, stickers
7. **Additional Languages**: Add more language options beyond Kazakh, Russian, English

## Security Considerations

- No sensitive data in logs
- API keys via environment variables
- Non-root user in Docker container
- Database credentials not exposed
- Input sanitization for LLM prompts



