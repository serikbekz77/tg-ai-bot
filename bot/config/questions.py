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
# Each question has translations in Kazakh, Russian, and English
ONBOARDING_QUESTIONS = [
    {
        "index": 0,
        "topic": "name_and_age",
        "kazakh": "Сәлем! Сізбен танысқаныма қуаныштымын! 😊 Алдымен - сізді қалай атауға болады? Және қанша жасыңыз, егер сұрауға болатын болса?",
        "russian": "Привет! Очень рад познакомиться! 😊 Для начала - как мне тебя называть? И сколько тебе лет, если не секрет?",
        "english": "Hey there! I'm really excited to meet you! 😊 First things first - what should I call you? And how old are you, if you don't mind me asking?"
    },
    {
        "index": 1,
        "topic": "occupation",
        "kazakh": "Танысқаныма қуаныштымын! Енді айтыңызшы, сіз не істейсіз? Оқып жатырсыз ба, жұмыс істейсіз бе, әлде екеуі де ме?",
        "russian": "Рад познакомиться! Так скажи, чем ты занимаешься? Учишься, работаешь, или и то, и другое?",
        "english": "Nice to meet you! So tell me, what do you do? Are you studying, working, or maybe a bit of both?"
    },
    {
        "index": 2,
        "topic": "hobbies",
        "kazakh": "Керемет! Енді қызықты бөлім - сіз бос уақытыңызда не істейсіз? Қандай хобби немесе қызығушылықтарыңыз бар?",
        "russian": "Круто! Теперь самое интересное - что ты любишь делать в свободное время? Какие у тебя хобби или увлечения?",
        "english": "Cool! Now the fun stuff - what do you like to do when you're not busy? Any hobbies or things you're really into?"
    },
    {
        "index": 3,
        "topic": "relaxation",
        "kazakh": "Менің ойымша, бұл керемет! Ал енді сіз демалуға келгенде не істейсіз? Netflix көретінсіз бе? Музыка тыңдайсыз ба? Сыртта серуендейсіз бе?",
        "russian": "Мне это нравится! А что насчет того, когда хочешь просто расслабиться? Смотришь Netflix? Слушаешь музыку? Любишь природу?",
        "english": "I love that! What about when you want to just chill and unwind? Netflix binger? Music lover? Outdoor adventurer?"
    },
    {
        "index": 4,
        "topic": "goals",
        "kazakh": "Керемет! Енді маңызды сұрақ - қазір сіз неге қол жеткізуге тырысып жатырсыз? Қандай мақсат немесе армандарыңыз бар?",
        "russian": "Отлично! А вот важный вопрос - к чему ты сейчас стремишься? Какая у тебя цель или мечта?",
        "english": "Awesome! Here's a big one - what's something you're really working towards right now? A goal or dream you have?"
    },
    {
        "index": 5,
        "topic": "challenges",
        "kazakh": "Бұл шабыттандырады! Ал қиындықтар туралы не айтасыз? Соңғы кезде ойыңызда не болды немесе шешуге тырысып жатқан нәрсе бар ма?",
        "russian": "Это вдохновляет! А что насчет трудностей? Есть что-то, что тебя беспокоит в последнее время или что ты пытаешься решить?",
        "english": "That's inspiring! What about challenges? Is there anything that's been on your mind lately or something you're trying to figure out?"
    },
    {
        "index": 6,
        "topic": "schedule_preference",
        "kazakh": "Түсінемін. Ең жеңіл сұрақ - сіз таңертеңгі адамсыз ба, әлде түнгі ба? Қашан өзіңізді ең қуатты сезінесіз?",
        "russian": "Понимаю. А вот полегче вопрос - ты больше жаворонок или сова? Когда ты чувствуешь себя наиболее энергичным?",
        "english": "I hear you. On a lighter note - are you more of a morning person or a night owl? When do you feel most alive?"
    },
    {
        "index": 7,
        "topic": "communication_style",
        "kazakh": "Түсіндім! Ал қалайша қарым-қатынас - сіз терең, мағыналы әңгімелерді ұнатасыз ба, әлде жылдам, қызықты әзіл-оспақты ма? Немесе көңіл-күйге байланысты екеуі де ме?",
        "russian": "Понял! А как насчет общения - ты предпочитаешь глубокие, содержательные разговоры или быстрый, веселый балагур? Или и то, и другое в зависимости от настроения?",
        "english": "Got it! How about communication - do you prefer deep, meaningful convos or quick, fun banter? Or maybe both depending on the mood?"
    },
    {
        "index": 8,
        "topic": "support_preference",
        "kazakh": "Мінсіз! Ал достардан сіз ең көп қандай қолдауды бағалайсыз? Тыңдайтын біреу, кеңес беретін, шабыттандыратын немесе тек күлдіретін біреу ме?",
        "russian": "Отлично! А какая поддержка от друзей тебе важнее всего? Кто-то, кто слушает, дает советы, мотивирует или просто смешит?",
        "english": "Perfect! What kind of support do you value most from friends? Someone to listen, give advice, motivate you, or just make you laugh?"
    },
    {
        "index": 9,
        "topic": "personality",
        "kazakh": "Соңғы сұрақ! Егер сіз өз даңғызыңызды немесе тұлғаңызды бірнеше сөзбен сипаттауға тура келсе, не дейсіз? Көп ойламаңыз - тек сезіміңізбен!",
        "russian": "Последний вопрос! Если бы тебе нужно было описать свою атмосферу или личность в нескольких словах, что бы ты сказал? Не думай слишком много - просто следуй интуиции!",
        "english": "Last one! If you could describe your vibe or personality in a few words, what would you say? Don't overthink it - just go with your gut!"
    }
]

# Welcome message after completing onboarding - multilingual
ONBOARDING_COMPLETE_MESSAGES = {
    "kazakh": """
Уай! Мен сізді енді әлдеқайда жақсы білемін! 🎉

Менде сіз туралы өте жақсы түсінік бар, және шынайы айтқанда, сіз шынымен де керемет адамсыз. 

Мен сізбен уақыт-уақыт байланыса беремін - ешқандай жұмбақ емес, тек сіз туралы естеріңде қалатын дос сияқты. 

Жақында кездесеміз! 👋
""",
    "russian": """
Вау, теперь я знаю тебя намного лучше! 🎉

У меня сложилось хорошее представление о том, кто ты, и честно говоря, ты кажешься действительно крутым человеком. 

Я буду время от времени с тобой связываться - не в навязчивой манере, просто как друг, который действительно помнит о тебе. 

Скоро поговорим! 👋
""",
    "english": """
Wow, I feel like I know you so much better now! 🎉

I've got a pretty good picture of who you are, and honestly, you seem like a really cool person. 

I'll be checking in on you from time to time - not in a creepy way, just like a friend who actually remembers stuff about you. 

Talk soon! 👋
"""
}

# Backward compatibility
ONBOARDING_COMPLETE_MESSAGE = ONBOARDING_COMPLETE_MESSAGES["english"]

def get_question(index: int) -> dict:
    """Get a specific question by index."""
    if 0 <= index < len(ONBOARDING_QUESTIONS):
        return ONBOARDING_QUESTIONS[index]
    return None

def get_question_text(index: int, language: str = "english") -> str:
    """
    Get just the question text by index and language.
    
    Args:
        index: Question index (0-9)
        language: Language code ("kazakh", "russian", "english")
    
    Returns:
        Question text in specified language or None if not found
    """
    question = get_question(index)
    if not question:
        return None
    
    # Normalize language code
    lang = language.lower() if language else "english"
    
    # Return question in requested language, fallback to English
    return question.get(lang, question.get("english", None))

def get_onboarding_complete_message(language: str = "english") -> str:
    """
    Get onboarding completion message in specified language.
    
    Args:
        language: Language code ("kazakh", "russian", "english")
    
    Returns:
        Completion message in specified language
    """
    lang = language.lower() if language else "english"
    return ONBOARDING_COMPLETE_MESSAGES.get(lang, ONBOARDING_COMPLETE_MESSAGES["english"])

def get_total_questions() -> int:
    """Get total number of onboarding questions."""
    return len(ONBOARDING_QUESTIONS)



