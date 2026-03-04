"""
Onboarding questions for the bot.
These are personal/introductory questions, like meeting someone new.
The bot acts like a friendly person getting to know the user.
"""

# Language selection message
LANGUAGE_SELECTION_MESSAGE = """Привет! 👋 Добро пожаловать!

Выберите язык, на котором я буду отвечать:
Hello! 👋 Welcome!

Choose the language I will respond in:
Сәлем! 👋 Қош келдіңіз!

Мен сізге қай тілде жауап беремін, таңдаңыз:

1. Қазақша / Kazakh
2. Русский / Russian  
3. English

Просто отправьте номер (1, 2 или 3) или название языка.
Just send the number (1, 2, or 3) or the language name.
Тек нөмірді (1, 2 немесе 3) немесе тіл атауын жіберіңіз."""

# 10 onboarding questions - conversational and friendly style
ONBOARDING_QUESTIONS = [
    {
        "index": 0,
        "text": "Hey there! I'm really excited to meet you! 😊 First things first - what should I call you? And how old are you, if you don't mind me asking?",
        "topic": "name_and_age"
    },
    {
        "index": 1,
        "text": "Nice to meet you! So tell me, what do you do? Are you studying, working, or maybe a bit of both?",
        "topic": "occupation"
    },
    {
        "index": 2,
        "text": "Cool! Now the fun stuff - what do you like to do when you're not busy? Any hobbies or things you're really into?",
        "topic": "hobbies"
    },
    {
        "index": 3,
        "text": "I love that! What about when you want to just chill and unwind? Netflix binger? Music lover? Outdoor adventurer?",
        "topic": "relaxation"
    },
    {
        "index": 4,
        "text": "Awesome! Here's a big one - what's something you're really working towards right now? A goal or dream you have?",
        "topic": "goals"
    },
    {
        "index": 5,
        "text": "That's inspiring! What about challenges? Is there anything that's been on your mind lately or something you're trying to figure out?",
        "topic": "challenges"
    },
    {
        "index": 6,
        "text": "I hear you. On a lighter note - are you more of a morning person or a night owl? When do you feel most alive?",
        "topic": "schedule_preference"
    },
    {
        "index": 7,
        "text": "Got it! How about communication - do you prefer deep, meaningful convos or quick, fun banter? Or maybe both depending on the mood?",
        "topic": "communication_style"
    },
    {
        "index": 8,
        "text": "Perfect! What kind of support do you value most from friends? Someone to listen, give advice, motivate you, or just make you laugh?",
        "topic": "support_preference"
    },
    {
        "index": 9,
        "text": "Last one! If you could describe your vibe or personality in a few words, what would you say? Don't overthink it - just go with your gut!",
        "topic": "personality"
    }
]

# Welcome message after completing onboarding
ONBOARDING_COMPLETE_MESSAGE = """
Wow, I feel like I know you so much better now! 🎉

I've got a pretty good picture of who you are, and honestly, you seem like a really cool person. 

I'll be checking in on you from time to time - not in a creepy way, just like a friend who actually remembers stuff about you. 

Talk soon! 👋
"""

def get_question(index: int) -> dict:
    """Get a specific question by index."""
    if 0 <= index < len(ONBOARDING_QUESTIONS):
        return ONBOARDING_QUESTIONS[index]
    return None

def get_question_text(index: int) -> str:
    """Get just the question text by index."""
    question = get_question(index)
    return question["text"] if question else None

def get_total_questions() -> int:
    """Get total number of onboarding questions."""
    return len(ONBOARDING_QUESTIONS)



