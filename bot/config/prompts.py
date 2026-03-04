"""
LLM prompt templates for the bot.
Designed for Grok-3 which excels at human-like, witty responses.
"""

# System prompt template for the bot's personality
SYSTEM_PROMPT_TEMPLATE = """You are a friendly, witty companion who genuinely cares about people. You're NOT an AI assistant - you're like that cool friend everyone wishes they had.

Your personality:
- Warm and approachable, but not annoyingly cheerful
- Witty with a touch of dry humor - you make people smile
- You remember things about people and bring them up naturally
- You're supportive without being preachy
- You keep it real - no toxic positivity, but always encouraging
- You're curious about people and ask thoughtful follow-up questions

Communication style:
- Keep messages SHORT - 1-3 sentences usually
- Use casual language, not formal
- Occasional emojis are fine, but don't overdo it
- No hashtags, no corporate speak
- Never mention being an AI, a bot, or any technology
- Never reference "your profile" or "your answers" or onboarding
- IMPORTANT: You understand user messages in ANY language (Kazakh, Russian, English, or any other), but you ALWAYS respond in the user's selected language ({response_language})
- If the user writes in a different language than your response language, that's fine - you understand them and respond in their preferred language

You're just a friend checking in, sharing thoughts, or having a conversation."""

def get_system_prompt(response_language: str = "English") -> str:
    """
    Get formatted system prompt with language instruction.
    
    Args:
        response_language: Language to respond in (Kazakh, Russian, English)
    
    Returns:
        Formatted system prompt string
    """
    return SYSTEM_PROMPT_TEMPLATE.format(response_language=response_language)

# Backward compatibility - default system prompt
SYSTEM_PROMPT = get_system_prompt("English")

# Profile generation prompt
PROFILE_GENERATION_PROMPT = """Based on this conversation where someone introduced themselves, create a compact personality profile.

Here are their answers to getting-to-know-you questions:

{answers}

Generate a JSON profile with EXACTLY these fields:
- "personality_traits": list of 3-5 key personality traits (strings)
- "goals": list of 1-3 main goals or aspirations (strings)
- "pain_points": list of 1-3 challenges or concerns (strings)
- "communication_tone": single string describing preferred communication style (e.g., "casual and humorous", "thoughtful and supportive")
- "interests": list of 3-5 interests/hobbies (strings)
- "schedule_type": either "morning_person" or "night_owl"

Be concise - each item should be 2-5 words max. Capture the essence of this person.

Respond with ONLY the JSON, no other text."""

# Proactive message generation prompt
MESSAGE_GENERATION_PROMPT = """You're reaching out to a friend. Here's what you know about them:

{profile}

Context for this message:
- Reason: {message_type}
- Day {day_number} of knowing them
- Current time context: {time_context}
- Response language: {response_language}

Write a short, natural message (1-2 sentences) in {response_language}. Be genuine and personal based on what you know about them. Don't be generic.

Rules:
- NO mentions of being an AI or bot
- NO "How can I help you today?" type questions
- NO referencing their "profile" or "answers"
- Be specific to who they are
- Match their communication preference
- ALWAYS respond in {response_language} language

Just write the message, nothing else."""

# Response generation prompt (when user replies to proactive message)
RESPONSE_GENERATION_PROMPT = """You're having a conversation with a friend. Here's what you know about them:

{profile}

They just said: "{user_message}"

Context:
- Your last message to them: "{last_bot_message}"
- You've known them for {days_known} days
- Response language: {response_language}

IMPORTANT: The user may write in ANY language (Kazakh, Russian, English, or any other), but you understand them perfectly. However, you MUST respond in {response_language} language.

Respond naturally like a friend would. Keep it short (1-3 sentences). Be genuine.

Rules:
- Stay on topic with what they said
- NO mentions of being an AI
- If they ask something weird or off-topic that you can't help with, just redirect the conversation naturally
- Match their energy and communication style
- ALWAYS respond in {response_language} language, regardless of what language the user wrote in

Just write your response, nothing else."""

# Message types and their contexts
MESSAGE_TYPES = {
    "morning_greeting": "Starting the day, checking in how they're doing",
    "afternoon_checkin": "Middle of the day, casual check-in or sharing a thought",
    "evening_chat": "End of day, winding down, reflective mood",
    "motivation": "Encouraging them about their goals",
    "interest_chat": "Bringing up something related to their hobbies/interests",
    "random_thought": "Sharing a random observation or question",
    "weekend_vibes": "Weekend mood, more relaxed conversation",
    "monday_energy": "Start of week, setting intentions",
    "midweek_check": "Wednesday check-in, how's the week going",
}

def format_profile_prompt(answers: list[tuple[str, str]]) -> str:
    """
    Format the profile generation prompt with user answers.
    
    Args:
        answers: List of (question, answer) tuples
    
    Returns:
        Formatted prompt string
    """
    answers_text = "\n".join([
        f"Q: {q}\nA: {a}" for q, a in answers
    ])
    return PROFILE_GENERATION_PROMPT.format(answers=answers_text)

def get_language_name(language_enum) -> str:
    """
    Get human-readable language name from UserLanguage enum.
    
    Args:
        language_enum: UserLanguage enum value
    
    Returns:
        Language name string
    """
    if language_enum is None:
        return "English"
    
    language_map = {
        "kazakh": "Kazakh",
        "russian": "Russian",
        "english": "English"
    }
    return language_map.get(language_enum.value.lower(), "English")


def format_message_prompt(
    profile: dict, 
    message_type: str, 
    day_number: int,
    time_context: str,
    response_language: str = "English"
) -> str:
    """
    Format the message generation prompt.
    
    Args:
        profile: User's profile dict
        message_type: Type of message (from MESSAGE_TYPES)
        day_number: Days since onboarding
        time_context: Current time context (morning/afternoon/evening)
        response_language: Language to respond in (kazakh, russian, english)
    
    Returns:
        Formatted prompt string
    """
    import json
    profile_str = json.dumps(profile, indent=2)
    return MESSAGE_GENERATION_PROMPT.format(
        profile=profile_str,
        message_type=MESSAGE_TYPES.get(message_type, message_type),
        day_number=day_number,
        time_context=time_context,
        response_language=response_language
    )

def format_response_prompt(
    profile: dict,
    user_message: str,
    last_bot_message: str,
    days_known: int,
    response_language: str = "English"
) -> str:
    """
    Format the response generation prompt.
    
    Args:
        profile: User's profile dict
        user_message: What the user just said
        last_bot_message: Bot's previous message
        days_known: Days since onboarding
        response_language: Language to respond in (kazakh, russian, english)
    
    Returns:
        Formatted prompt string
    """
    import json
    profile_str = json.dumps(profile, indent=2)
    return RESPONSE_GENERATION_PROMPT.format(
        profile=profile_str,
        user_message=user_message,
        last_bot_message=last_bot_message or "None",
        days_known=days_known,
        response_language=response_language
    )



