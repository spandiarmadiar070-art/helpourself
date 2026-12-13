import json
import os
import random
from datetime import datetime

from dotenv import load_dotenv

import httpx
import bs4
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)


# ============================================================
# НАСТРОЙКИ
# ============================================================

# ВСТАВЬ НОВЫЙ TELEGRAM TOKEN ТОЛЬКО СЮДА
load_dotenv()
TELEGRAM_TOKEN = os.getenv("BOT_TOKEN")

# Файл, в котором будут сохраняться цели и статистика
DATA_FILE = "users_data.json"


# ============================================================
# ПРОФИЛИ УЧАСТНИКОВ
# ============================================================

# Это внутренние ID профилей бота, а не Telegram ID пользователей.
PROFILES = {
    "1001": {"name": "Диана", "color": "🔴 Красный", "about": "Любит творчество и общение."},
    "1002": {"name": "Мадияр", "color": "🟢 Зелёный", "about": "Любит спорт, развитие и новые идеи."},
    "1003": {"name": "Аян", "color": "🔵 Синий", "about": "Интересуется технологиями и обучением."},
    "1004": {"name": "Амир", "color": "🟡 Жёлтый", "about": "Любит юмор и активный отдых."},
    "1005": {"name": "Алина", "color": "🟣 Фиолетовый", "about": "Интересуется языками и книгами."},
    "1006": {"name": "Арман", "color": "🟠 Оранжевый", "about": "Любит футбол и командные игры."},
}


# ============================================================
# КНОПКИ TELEGRAM
# ============================================================

reply_keyboard = ReplyKeyboardMarkup(
    [["о боте", "вауу", "хзз"]],
    resize_keyboard=True
)

inline_keyboard = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton("о боте", callback_data="about_bot"),
            InlineKeyboardButton("вауу", callback_data="wow"),
            InlineKeyboardButton("хзз", callback_data="unknown"),
        ]
    ]
)


# ============================================================
# ФАКТЫ ПРО БОКС
# ============================================================

BOXING_FACTS = [
    "🥊 Рокки Марчиано завершил профессиональную карьеру с результатом 49 побед и 0 поражений.",

    "🥊 Бокс стал олимпийским видом спорта в 1904 году.",

    "🥊 Бернард Хопкинс стал чемпионом мира в возрасте 46 лет.",

    "🥊 Уилфред Бенитес стал чемпионом мира в возрасте 17 лет.",

    "🥊 Джо Луис удерживал чемпионский титул более 11 лет.",

    "🥊 По данным статьи Sports.ru, бой Бёрк — Боуэн продолжался 7 часов 19 минут.",

    "🥊 В 2003 году появился необычный вид спорта — шахбокс.",

    "🥊 Ламар Кларк одержал 44 победы подряд нокаутом.",

    "🥊 Джордж Форман одержал 68 побед нокаутом.",

    "🥊 Арчи Мур, согласно статье Sports.ru, отправил в нокдаун 145 соперников.",
]


BOXING_SOURCE = (
    "https://www.sports.ru/boxing/blogs/2402405.html"
)


# ============================================================
# ФАКТЫ ПРО ФУТБОЛ
# ============================================================

FOOTBALL_FACTS = [
    "⚽ Обычный футбольный матч состоит из двух таймов по 45 минут.",

    "⚽ Пенальти выполняется с расстояния 11 метров от ворот.",

    "⚽ Хет-трик — это три гола одного игрока в одном матче.",

    "⚽ Красная карточка означает удаление игрока с поля.",

    "⚽ Жёлтая карточка является предупреждением.",

    "⚽ Вратарь может использовать руки в своей штрафной площади.",

    "⚽ Автогол — это гол в собственные ворота.",

    "⚽ Чемпионат мира проводится среди национальных сборных.",

    "⚽ Лига чемпионов УЕФА — один из главных клубных турниров Европы.",

    "⚽ Футбол является одним из самых популярных видов спорта в мире.",
]


# ============================================================
# СОВЕТЫ ПО САМОРАЗВИТИЮ
# ============================================================

TIPS = [
    "💡 Начни с маленькой цели. Лучше 10 минут каждый день, чем два часа один раз в неделю.",

    "💡 Убери одно отвлечение. Например, положи телефон подальше на время учёбы.",

    "💡 Запиши три главные задачи на сегодня и начни с самой важной.",

    "💡 Если задача кажется огромной — раздели её на действия по 5–15 минут.",

    "💡 Каждый вечер спроси себя: «Что сегодня получилось хорошо?»",

    "💡 Не пытайся изменить всю жизнь за один день. Стабильность важнее резкого старта.",

    "💡 Читай хотя бы несколько страниц в день. Главное — регулярность.",

    "💡 Учись объяснять то, что узнал. Если можешь объяснить просто — ты действительно понял.",

    "💡 Сравнивай себя прежде всего с собой вчерашним.",

    "💡 Сон — часть продуктивности. Отдых помогает сохранять концентрацию.",

    "💡 Если нет мотивации, попробуй начать всего на пять минут.",

    "💡 Ошибка — это информация о том, что можно улучшить.",
]


# ============================================================
# МОТИВАЦИОННЫЕ ЦИТАТЫ
# ============================================================

QUOTES = [
    "🔥 Маленький прогресс каждый день превращается в большой результат.",

    "🔥 Не обязательно быть лучшим сегодня. Нужно стать лучше, чем вчера.",

    "🔥 Дисциплина помогает делать то, что не хочется делать.",

    "🔥 Большая цель начинается с одного маленького действия.",

    "🔥 Ты не обязан сделать всё сразу. Сделай следующий шаг.",

    "🔥 Результат приходит к тем, кто продолжает работать после первого неудачного дня.",

    "🔥 Твой сегодняшний выбор формирует твоё завтрашнее состояние.",

    "🔥 Сначала действие, потом мотивация.",
]


# ============================================================
# ПОЛЕЗНЫЕ ПРИВЫЧКИ
# ============================================================

HABITS = [
    "📚 10 минут чтения",

    "🇬🇧 10 новых английских слов",

    "🏃 15 минут физической активности",

    "💧 Выпить воды",

    "🧹 Убрать рабочее место",

    "📵 30 минут без социальных сетей",

    "🧠 Выучить одну новую вещь",

    "✍️ Записать планы на завтра",

    "😴 Лечь спать вовремя",

    "🎯 Сделать одну важную задачу до развлечений",
]


# ============================================================
# АНГЛИЙСКИЙ
# ============================================================

ENGLISH = {
    "a2": [
        ("improve", "улучшать"),
        ("learn", "учить"),
        ("begin", "начинать"),
        ("finish", "заканчивать"),
        ("healthy", "здоровый"),
        ("strong", "сильный"),
        ("easy", "лёгкий"),
        ("difficult", "трудный"),
        ("habit", "привычка"),
        ("goal", "цель"),
        ("friend", "друг"),
        ("future", "будущее"),
        ("today", "сегодня"),
        ("tomorrow", "завтра"),
        ("important", "важный"),
    ],

    "b1": [
        ("achieve", "достигать"),
        ("develop", "развивать"),
        ("experience", "опыт"),
        ("decision", "решение"),
        ("opportunity", "возможность"),
        ("successful", "успешный"),
        ("challenge", "трудность"),
        ("improve", "улучшать"),
        ("knowledge", "знания"),
        ("mistake", "ошибка"),
        ("confidence", "уверенность"),
        ("focus", "сосредоточенность"),
        ("effort", "усилие"),
        ("progress", "прогресс"),
        ("skill", "навык"),
    ],

    "b2": [
        ("consequence", "последствие"),
        ("perspective", "точка зрения"),
        ("significant", "значительный"),
        ("reliable", "надёжный"),
        ("determine", "определять"),
        ("approach", "подход"),
        ("benefit", "преимущество"),
        ("influence", "влияние"),
        ("evidence", "доказательство"),
        ("maintain", "поддерживать"),
        ("involve", "включать"),
        ("reduce", "уменьшать"),
        ("avoid", "избегать"),
        ("require", "требовать"),
        ("consider", "рассматривать"),
    ],

    "c1": [
        ("inevitable", "неизбежный"),
        ("substantial", "значительный"),
        ("ambiguous", "двусмысленный"),
        ("coherent", "связный"),
        ("contemporary", "современный"),
        ("controversial", "спорный"),
        ("distinguish", "различать"),
        ("implement", "внедрять"),
        ("justify", "обосновывать"),
        ("persuasive", "убедительный"),
        ("relevant", "уместный"),
        ("subsequent", "последующий"),
        ("underlying", "лежащий в основе"),
        ("widespread", "широко распространённый"),
        ("assess", "оценивать"),
    ],
}


# ============================================================
# ШУТКИ
# ============================================================

JOKES = [
    "😂 Решил начать новую жизнь с понедельника. Понедельник решил начать с меня.",

    "😂 — Почему ты не сделал домашку?\n— Я решил не мешать учителю проверять мои знания.",

    "😂 Моя сила воли очень сильная. Особенно когда я решаю завтра начать заниматься.",

    "😂 — Ты занимаешься спортом?\n— Конечно. Каждый день бегаю от дедлайнов.",

    "😂 Купил книгу «Как перестать откладывать дела». Прочитаю завтра.",

    "😂 — Как проходит саморазвитие?\n— Отлично. Уже развился до уровня «ещё пять минут полежу».",

    "😂 Будильник утром: «Вставай!»\nЯ: «У нас с тобой разные жизненные цели».",
]


# ============================================================
# КАРТИНКИ
# ============================================================

BOXING_IMAGE = (
    "https://commons.wikimedia.org/wiki/"
    "Special:FilePath/Boxing_gloves.jpg?width=800"
)

FOOTBALL_IMAGE = (
    "https://commons.wikimedia.org/wiki/"
    "Special:FilePath/Football_ball.jpg?width=800"
)


# ============================================================
# РАБОТА С ДАННЫМИ
# ============================================================

def load_data():
    """Загружает данные пользователей из JSON."""

    if not os.path.exists(DATA_FILE):
        return {}

    try:
        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    except Exception:
        return {}


def save_data(data):
    """Сохраняет данные пользователей."""

    with open(
        DATA_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )


def get_user(data, user_id):
    """Создаёт профиль пользователя, если его ещё нет."""

    user_id = str(user_id)

    if user_id not in data:
        data[user_id] = {
            "goals": [],
            "completed": 0,
            "messages": 0,
            "created": datetime.now().strftime("%Y-%m-%d")
        }

    return data[user_id]


# ============================================================
# ПРОФИЛИ
# ============================================================

async def profiles_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    text = "👥 ПРОФИЛИ УЧАСТНИКОВ\n\n"

    for profile_id, profile in PROFILES.items():
        text += (
            f"{profile['color']} {profile['name']}\n"
            f"🆔 ID: {profile_id}\n\n"
        )

    text += "Чтобы посмотреть профиль, напиши: /profile ID\nНапример: /profile 1001"
    await update.message.reply_text(text)


async def profile_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not context.args:
        await update.message.reply_text(
            "Напиши ID профиля. Например: /profile 1001\n\n"
            "Список всех профилей: /profiles"
        )
        return

    profile_id = context.args[0]
    profile = PROFILES.get(profile_id)

    if profile is None:
        await update.message.reply_text(
            "❌ Такого профиля нет. Посмотри доступные профили командой /profiles."
        )
        return

    await update.message.reply_text(
        "👤 ПРОФИЛЬ УЧАСТНИКА\n\n"
        f"Имя: {profile['name']}\n"
        f"Цвет: {profile['color']}\n"
        f"ID профиля: {profile_id}\n"
        f"О себе: {profile['about']}"
    )


# ============================================================
# START
# ============================================================

async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    data = load_data()

    user = get_user(
        data,
        update.effective_user.id
    )

    user["messages"] += 1

    save_data(data)

    await update.message.reply_text(
        "Привет! Я бот для саморазвития 🚀\n\n"
        "Я помогу тебе учиться, ставить цели и развивать полезные привычки.\n\n"
        "Выбирай кнопки внизу экрана или нажми кнопку под следующим сообщением.",
        reply_markup=reply_keyboard
    )

    await update.message.reply_text(
        "Выбери действие:",
        reply_markup=inline_keyboard
    )


async def on_button(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query
    await query.answer()

    if query.data == "about_bot":
        answer = (
            "🤖 Я бот для саморазвития!\n\n"
            "Я помогаю ставить цели, учиться, "
            "развивать привычки и сохранять мотивацию.\n\n"
            "Напиши /help, чтобы увидеть все команды."
        )

    elif query.data == "wow":
        answer = random.choice(TIPS)

    else:
        answer = "😄 Я бот для саморазвития. Напиши /help, чтобы посмотреть мои команды."

    await query.message.reply_text(answer)


async def on_reply(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    text = update.message.text

    if text == "о боте":
        answer = (
            "🤖 Я бот для саморазвития!\n\n"
            "Помогаю ставить цели, учиться и развивать полезные привычки.\n"
            "Напиши /help, чтобы увидеть все команды."
        )

    elif text == "вауу":
        answer = random.choice(TIPS)

    elif text == "хзз":
        answer = random.choice(JOKES)

    else:
        return

    await update.message.reply_text(answer)


# ============================================================
# HELP
# ============================================================

async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "📚 КОМАНДЫ БОТА\n\n"

        "🚀 СТАРТ\n"
        "/start — начать работу\n"
        "/help — список команд\n"
        "/profiles — все профили участников\n"
        "/profile ID — посмотреть профиль\n\n"

        "🎯 САМОРАЗВИТИЕ\n"
        "/tip — случайный совет\n"
        "/goal — создать цель\n"
        "/goals — мои цели\n"
        "/done — выполнить цель\n"
        "/habit — полезная привычка\n"
        "/focus — режим концентрации\n"
        "/quote — мотивационная цитата\n"
        "/stats — моя статистика\n"
        "/reset — очистить цели\n\n"

        "🇬🇧 АНГЛИЙСКИЙ\n"
        "/english — случайный уровень\n"
        "/a2 — английский A2\n"
        "/b1 — английский B1\n"
        "/b2 — английский B2\n"
        "/c1 — английский C1\n\n"

        "⚽ СПОРТ\n"
        "/boxing — интересный факт про бокс\n"
        "/football — интересный факт про футбол\n\n"

        "😂 РАЗВЛЕЧЕНИЯ\n"
        "/joke — шутка\n"
        "/meme — спортивная картинка\n\n"

        "🌍 ИНТЕРНЕТ\n"
        "/world вопрос — поиск информации\n\n"

        "💧 ЗДОРОВЫЕ ПРИВЫЧКИ\n"
        "/water — напоминание пить воду каждый час\n\n"

        "Пример:\n"
        "/goal выучить 20 английских слов"
    )


# ============================================================
# СОВЕТ
# ============================================================

async def tip_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    tip = random.choice(TIPS)

    await update.message.reply_text(
        "💡 СОВЕТ ДНЯ\n\n"
        f"{tip}\n\n"
        "Попробуй применить его сегодня."
    )


# ============================================================
# ЦЕЛИ
# ============================================================

async def goal_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not context.args:
        await update.message.reply_text(
            "🎯 Напиши цель после команды.\n\n"
            "Например:\n"
            "/goal выучить 20 английских слов\n\n"
            "/goal читать 10 страниц каждый день"
        )
        return

    goal = " ".join(context.args)

    data = load_data()

    user = get_user(
        data,
        update.effective_user.id
    )

    user["goals"].append({
        "text": goal,
        "created": datetime.now().strftime(
            "%Y-%m-%d"
        )
    })

    save_data(data)

    await update.message.reply_text(
        "🎯 ЦЕЛЬ ДОБАВЛЕНА!\n\n"
        f"✅ {goal}\n\n"
        "Теперь главное — сделать первый маленький шаг."
    )


# ============================================================
# СПИСОК ЦЕЛЕЙ
# ============================================================

async def goals_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    data = load_data()

    user = get_user(
        data,
        update.effective_user.id
    )

    goals = user["goals"]

    if not goals:
        await update.message.reply_text(
            "🎯 У тебя пока нет целей.\n\n"
            "Создай первую:\n"
            "/goal выучить 20 английских слов"
        )
        return

    text = "🎯 ТВОИ ЦЕЛИ\n\n"

    for index, goal in enumerate(
        goals,
        start=1
    ):
        text += f"{index}. ⬜ {goal['text']}\n"

    text += (
        "\nЧтобы выполнить цель, используй:\n"
        "/done номер\n\n"
        "Например:\n"
        "/done 1"
    )

    await update.message.reply_text(text)


# ============================================================
# ВЫПОЛНЕНИЕ ЦЕЛИ
# ============================================================

async def done_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not context.args:
        await update.message.reply_text(
            "Напиши номер выполненной цели.\n\n"
            "Например:\n"
            "/done 1"
        )
        return

    try:
        number = int(context.args[0])

    except ValueError:
        await update.message.reply_text(
            "❌ Нужно написать номер цели.\n"
            "Например: /done 1"
        )
        return

    data = load_data()

    user = get_user(
        data,
        update.effective_user.id
    )

    goals = user["goals"]

    if number < 1 or number > len(goals):
        await update.message.reply_text(
            "❌ Такой цели нет."
        )
        return

    completed_goal = goals.pop(number - 1)

    user["completed"] += 1

    save_data(data)

    await update.message.reply_text(
        "🔥 ЦЕЛЬ ВЫПОЛНЕНА!\n\n"
        f"✅ {completed_goal['text']}\n\n"
        "Отлично. Теперь следующий шаг."
    )


# ============================================================
# ПОЛЕЗНАЯ ПРИВЫЧКА
# ============================================================

async def habit_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    habit = random.choice(HABITS)

    await update.message.reply_text(
        "🧠 ПОЛЕЗНАЯ ПРИВЫЧКА\n\n"
        f"{habit}\n\n"
        "Попробуй выполнить её сегодня."
    )


# ============================================================
# ФОКУС
# ============================================================

async def focus_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "🎯 РЕЖИМ ФОКУСА\n\n"
        "Поставь таймер на 25 минут.\n"
        "Убери телефон.\n"
        "Закрой ненужные вкладки.\n"
        "Выбери одну задачу.\n\n"
        "25 минут — только одна задача.\n\n"
        "После этого сделай короткий перерыв. 💪"
    )


# ============================================================
# ЦИТАТА
# ============================================================

async def quote_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    quote = random.choice(QUOTES)

    await update.message.reply_text(
        quote
    )


# ============================================================
# СТАТИСТИКА
# ============================================================

async def stats_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    data = load_data()

    user = get_user(
        data,
        update.effective_user.id
    )

    goals_count = len(user["goals"])
    completed = user["completed"]

    await update.message.reply_text(
        "📊 ТВОЙ ПРОГРЕСС\n\n"
        f"🎯 Активных целей: {goals_count}\n"
        f"✅ Выполненных целей: {completed}\n"
        f"💬 Сообщений боту: {user['messages']}\n"
        f"📅 С нами с: {user['created']}\n\n"
        "Помни: прогресс — это не скорость, а движение."
    )


# ============================================================
# СБРОС ЦЕЛЕЙ
# ============================================================

async def reset_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    data = load_data()

    user = get_user(
        data,
        update.effective_user.id
    )

    user["goals"] = []

    save_data(data)

    await update.message.reply_text(
        "🗑️ Активные цели очищены.\n\n"
        "Можешь начать заново."
    )


# ============================================================
# АНГЛИЙСКИЙ
# ============================================================

async def english_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    level = random.choice(
        ["a2", "b1", "b2", "c1"]
    )

    words = random.sample(
        ENGLISH[level],
        7
    )

    text = (
        f"🇬🇧 АНГЛИЙСКИЙ — {level.upper()}\n\n"
    )

    for english, russian in words:
        text += (
            f"🔹 {english} — {russian}\n"
        )

    text += (
        "\n💡 Совет:\n"
        "Составь предложение хотя бы с "
        "тремя словами."
    )

    await update.message.reply_text(text)


async def english_level_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    level = update.message.text[
        1:
    ].lower()

    if level not in ENGLISH:
        return

    words = random.sample(
        ENGLISH[level],
        10
    )

    text = (
        f"🇬🇧 АНГЛИЙСКИЙ — {level.upper()}\n\n"
    )

    for english, russian in words:
        text += (
            f"🔹 {english} — {russian}\n"
        )

    text += (
        "\n🧠 Задание:\n"
        "Выбери 3 слова и составь "
        "с ними предложения на английском."
    )

    await update.message.reply_text(text)


# ============================================================
# БОКС
# ============================================================

async def boxing_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    fact = random.choice(
        BOXING_FACTS
    )

    await update.message.reply_text(
        "🥊 ИНТЕРЕСНЫЙ ФАКТ ПРО БОКС\n\n"
        f"{fact}\n\n"
        "Источник:\n"
        f"{BOXING_SOURCE}"
    )

    try:
        await update.message.reply_photo(
            photo=BOXING_IMAGE,
            caption="🥊 Бокс"
        )

    except Exception:
        pass


# ============================================================
# ФУТБОЛ
# ============================================================

async def football_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    fact = random.choice(
        FOOTBALL_FACTS
    )

    await update.message.reply_text(
        "⚽ ИНТЕРЕСНЫЙ ФАКТ ПРО ФУТБОЛ\n\n"
        f"{fact}"
    )

    try:
        await update.message.reply_photo(
            photo=FOOTBALL_IMAGE,
            caption="⚽ Футбол"
        )

    except Exception:
        pass


# ============================================================
# ШУТКА
# ============================================================

async def joke_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    joke = random.choice(
        JOKES
    )

    await update.message.reply_text(
        joke
    )


# ============================================================
# МЕМ / КАРТИНКА
# ============================================================

async def meme_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    image = random.choice(
        [
            BOXING_IMAGE,
            FOOTBALL_IMAGE
        ]
    )

    try:
        await update.message.reply_photo(
            photo=image,
            caption="😂 Спортивная картинка"

        )

    except Exception:
        await update.message.reply_text(
            "😂 Сегодня картинка не загрузилась."
        )


# ============================================================
# ПОИСК В ИНТЕРНЕТЕ
# ============================================================

async def world_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not context.args:
        await update.message.reply_text(
            "🌍 Напиши вопрос после /world.\n\n"
            "Например:\n"
            "/world как лучше учить английский?\n\n"
            "/world как улучшить память?\n\n"
            "/world что такое интервальное обучение?"
        )
        return

    question = " ".join(
        context.args
    )

    await update.message.reply_text(
        "🌍 Ищу информацию в интернете..."
    )

    try:

        url = (
            "https://html.duckduckgo.com/html/"
        )

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64)"
            )
        }

        async with httpx.AsyncClient(
            timeout=15,
            follow_redirects=True,
            headers=headers
        ) as client:

            response = await client.post(
                url,
                data={
                    "q": question
                }
            )

        soup = bs4.BeautifulSoup(
            response.text,
            "html.parser"
        )

        results = []

        for result in soup.select(
            ".result"
        ):

            title_element = result.select_one(
                ".result__a"
            )

            snippet_element = result.select_one(
                ".result__snippet"
            )

            if not title_element:
                continue

            title = title_element.get_text(
                " ",
                strip=True
            )

            link = title_element.get(
                "href",
                ""
            )

            snippet = ""

            if snippet_element:
                snippet = snippet_element.get_text(
                    " ",
                    strip=True
                )

            results.append(
                (
                    title,
                    link,
                    snippet
                )
            )

            if len(results) >= 5:
                break

        if not results:
            await update.message.reply_text(
                "🌍 Ничего не найдено.\n\n"
                "Попробуй сформулировать вопрос иначе."
            )
            return

        text = (
            "🌍 РЕЗУЛЬТАТЫ ПОИСКА\n\n"
            f"Запрос: {question}\n\n"
        )

        for index, (
            title,
            link,
            snippet
        ) in enumerate(
            results,
            start=1
        ):

            text += (
                f"{index}. {title}\n"
            )

            if snippet:
                text += (
                    f"{snippet}\n"
                )

            if link:
                text += (
                    f"{link}\n"
                )

            text += "\n"

        # Telegram ограничивает размер сообщения
        if len(text) > 3900:
            text = text[:3900] + "\n..."

        await update.message.reply_text(
            text,
            disable_web_page_preview=True
        )

    except Exception as error:

        print(
            f"Ошибка поиска: {error}"
        )

        await update.message.reply_text(
            "❌ Не получилось выполнить поиск.\n\n"
            "Попробуй ещё раз через несколько секунд."
        )


# ============================================================
# НАПОМИНАНИЕ О ВОДЕ
# ============================================================

async def water_reminder(
    context: ContextTypes.DEFAULT_TYPE
):

    await context.bot.send_message(
        chat_id=context.job.chat_id,
        text="💧 Напоминание: выпей немного воды!"
    )


async def water_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    chat_id = update.effective_chat.id

    job_name = (
        f"water_{chat_id}"
    )

    jobs = context.job_queue.get_jobs_by_name(
        job_name
    )

    # Если напоминание уже работает,
    # повторная команда его выключает.
    if jobs:

        for job in jobs:
            job.schedule_removal()

        await update.message.reply_text(
            "💧 Напоминание о воде выключено."
        )

        return

    # Включаем напоминание каждый час.
    context.job_queue.run_repeating(
        water_reminder,
        interval=60 * 60,
        first=60 * 60,
        chat_id=chat_id,
        name=job_name
    )

    await update.message.reply_text(
        "💧 Напоминание включено!\n\n"
        "Каждый час я буду напоминать "
        "тебе выпить воды.\n\n"
        "Чтобы выключить — снова напиши /water"
    )


# ============================================================
# ОБРАБОТКА ОШИБОК
# ============================================================

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    print(
        f"Ошибка бота: {context.error}"
    )


# ============================================================
# СОЗДАНИЕ БОТА
# ============================================================

def create_bot():

    application = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .build()
    )

    # Основные команды
    application.add_handler(
        CommandHandler(
            "start",
            start_command
        )
    )

    application.add_handler(
        CommandHandler(
            "help",
            help_command
        )
    )

    # Профили участников
    application.add_handler(
        CommandHandler(
            "profiles",
            profiles_command
        )
    )

    application.add_handler(
        CommandHandler(
            "profile",
            profile_command
        )
    )

    # Кнопки под сообщениями и кнопки внизу экрана
    application.add_handler(
        CallbackQueryHandler(on_button)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            on_reply
        )
    )

    # Саморазвитие
    application.add_handler(
        CommandHandler(
            "tip",
            tip_command
        )
    )

    application.add_handler(
        CommandHandler(
            "goal",
            goal_command
        )
    )

    application.add_handler(
        CommandHandler(
            "goals",
            goals_command
        )
    )

    application.add_handler(
        CommandHandler(
            "done",
            done_command
        )
    )

    application.add_handler(
        CommandHandler(
            "habit",
            habit_command
        )
    )

    application.add_handler(
        CommandHandler(
            "focus",
            focus_command
        )
    )

    application.add_handler(
        CommandHandler(
            "quote",
            quote_command
        )
    )

    application.add_handler(
        CommandHandler(
            "stats",
            stats_command
        )
    )

    application.add_handler(
        CommandHandler(
            "reset",
            reset_command
        )
    )

    # Английский
    application.add_handler(
        CommandHandler(
            "english",
            english_command
        )
    )

    application.add_handler(
        CommandHandler(
            "a2",
            english_level_command
        )
    )

    application.add_handler(
        CommandHandler(
            "b1",
            english_level_command
        )
    )

    application.add_handler(
        CommandHandler(
            "b2",
            english_level_command
        )
    )

    application.add_handler(
        CommandHandler(
            "c1",
            english_level_command
        )
    )

    # Спорт
    application.add_handler(
        CommandHandler(
            "boxing",
            boxing_command
        )
    )

    application.add_handler(
        CommandHandler(
            "football",
            football_command
        )
    )

    # Развлечения
    application.add_handler(
        CommandHandler(
            "joke",
            joke_command
        )
    )

    application.add_handler(
        CommandHandler(
            "meme",
            meme_command
        )
    )

    # Интернет
    application.add_handler(
        CommandHandler(
            "world",
            world_command
        )
    )

    # Вода
    application.add_handler(
        CommandHandler(
            "water",
            water_command
        )
    )

    # Обработчик ошибок
    application.add_error_handler(
        error_handler
    )

    return application


# ============================================================
# ЗАПУСК
# ============================================================

def main():

    # Проверяем только то, что токен действительно вставлен.
    # Сам токен здесь специально не прописываем.
    if (
        not TELEGRAM_TOKEN
        or TELEGRAM_TOKEN
        == "ВСТАВЬ_НОВЫЙ_ТОКЕН_СЮДА"
    ):

        print()
        print("❌ ОШИБКА")
        print()
        print(
            "Вставь Telegram Token "
            "в строку TELEGRAM_TOKEN."
        )
        print()

        return

    print()
    print("=" * 50)
    print("🚀 БОТ ДЛЯ САМОРАЗВИТИЯ")
    print("=" * 50)
    print()
    print("🟢 Бот запускается...")
    print()
    print("Команды:")
    print("/start")
    print("/help")
    print("/profiles")
    print("/profile ID")
    print("/tip")
    print("/goal")
    print("/goals")
    print("/done")
    print("/habit")
    print("/focus")
    print("/quote")
    print("/stats")
    print("/english")
    print("/a2 /b1 /b2 /c1")
    print("/boxing")
    print("/football")
    print("/joke")
    print("/meme")
    print("/world")
    print("/water")
    print()
    print("🟢 БОТ РАБОТАЕТ!")
    print()

    application = create_bot()

    # Запускаем Telegram polling.
    application.run_polling()


# ============================================================
# ЗАПУСК ПРОГРАММЫ
# ============================================================

if __name__ == "__main__":
    main()