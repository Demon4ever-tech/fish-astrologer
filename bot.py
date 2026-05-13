import asyncio
import os
import re
import hashlib
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile,
)
from dateutil import parser
from dotenv import load_dotenv

# Абсолютный путь к папке бота
BOT_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BOT_DIR, '.env'))

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN. Создай .env и добавь BOT_TOKEN=твой_токен")


# ─── ДАННЫЕ О РЫБАХ ──────────────────────────────────────────────────────────

@dataclass
class Fish:
    key: str
    name: str
    image: str
    text: str


FISHES = {
    "kilka": Fish(
        key="kilka",
        name="Килька стратегическая",
        image=os.path.join(BOT_DIR, "images", "kilka.jpg"),
        text=(
            "Ты — Килька стратегическая. Компактная, убедительная и неожиданно влиятельная. "
            "Снаружи — скромность, внутри — плотный характер, дымок опыта и способность "
            "собирать вокруг себя застолье."
        ),
    ),
    "pike": Fish(
        key="pike",
        name="Щука-управленец",
        image=os.path.join(BOT_DIR, "images", "pike.jpg"),
        text=(
            "Ты — Щука-управленец. Видишь слабые места системы, атакуешь точно и не тратишь "
            "силы на лишние всплески. Иногда пугаешь коллег одним только молчанием."
        ),
    ),
    "salmon": Fish(
        key="salmon",
        name="Лосось достигатор",
        image=os.path.join(BOT_DIR, "images", "salmon.jpg"),
        text=(
            "Ты — Лосось достигатор. Плывёшь против течения, потому что по течению могут все. "
            "Твоя суперсила — упорство, амбиции и лёгкая спортивная злость."
        ),
    ),
    "tuna": Fish(
        key="tuna",
        name="Тунец деловой",
        image=os.path.join(BOT_DIR, "images", "tuna.jpg"),
        text=(
            "Ты — Тунец деловой. Быстрый, плотный по смыслу и почти всегда в движении. "
            "Тебя сложно поймать, но если поймали — значит, будет польза."
        ),
    ),
    "flounder": Fish(
        key="flounder",
        name="Камбала адаптивная",
        image=os.path.join(BOT_DIR, "images", "flounder.jpg"),
        text=(
            "Ты — Камбала адаптивная. Умеешь лечь на дно ситуации, оценить обстановку и выждать момент. "
            "Тебя недооценивают только те, кто плохо смотрит под ноги."
        ),
    ),
    "herring": Fish(
        key="herring",
        name="Сельдь народная",
        image=os.path.join(BOT_DIR, "images", "herring.jpg"),
        text=(
            "Ты — Сельдь народная. Свой человек в любой компании. Умеешь быть простым, "
            "понятным и незаменимым, особенно когда вокруг начинается корпоративная гастрономия."
        ),
    ),
    "sturgeon": Fish(
        key="sturgeon",
        name="Осётр статусный",
        image=os.path.join(BOT_DIR, "images", "sturgeon.jpg"),
        text=(
            "Ты — Осётр статусный. В тебе чувствуется масштаб, выдержка и лёгкий привкус "
            "премиальности. Ты не суетишься — ты присутствуешь."
        ),
    ),
    "mackerel": Fish(
        key="mackerel",
        name="Скумбрия харизматичная",
        image=os.path.join(BOT_DIR, "images", "mackerel.jpg"),
        text=(
            "Ты — Скумбрия харизматичная. Яркая, заметная, с характером и внутренним огоньком. "
            "Можешь быть душой компании, даже если просто стоишь рядом с кулером."
        ),
    ),
    "perch": Fish(
        key="perch",
        name="Окунь боевой",
        image=os.path.join(BOT_DIR, "images", "perch.jpg"),
        text=(
            "Ты — Окунь боевой. Реагируешь быстро, споришь бодро, защищаешь своё и не боишься "
            "зайти в мутную воду. В хорошем смысле — рабочий хищник."
        ),
    ),
    "carp": Fish(
        key="carp",
        name="Карп основательный",
        image=os.path.join(BOT_DIR, "images", "carp.jpg"),
        text=(
            "Ты — Карп основательный. Любишь стабильность, понятные правила и результат, "
            "который можно потрогать. Пока другие шумят, ты спокойно набираешь вес."
        ),
    ),
    "cod": Fish(
        key="cod",
        name="Треска рациональная",
        image=os.path.join(BOT_DIR, "images", "cod.jpg"),
        text=(
            "Ты — Треска рациональная. Спокойная, практичная и полезная. Без лишней мишуры, "
            "зато с хорошей структурой, логикой и понятной ценностью."
        ),
    ),
    "salaka": Fish(
        key="salaka",
        name="Салака-энерджайзер",
        image=os.path.join(BOT_DIR, "images", "salaka.jpg"),
        text=(
            "Ты — Салака-энерджайзер. Маленький заряд большого хаоса. Тебя может быть немного, "
            "но эффект — как от совещания, которое внезапно стало продуктивным."
        ),
    ),
    "shark": Fish(
        key="shark",
        name="Акула переговоров",
        image=os.path.join(BOT_DIR, "images", "shark.jpg"),
        text=(
            "Ты — Акула переговоров. Чувствуешь кровь дедлайна в воде, заходишь уверенно и "
            "редко упускаешь своё. Главное — не съесть отдел продаж раньше времени."
        ),
    ),
    "eel": Fish(
        key="eel",
        name="Угорь дипломатичный",
        image=os.path.join(BOT_DIR, "images", "eel.jpg"),
        text=(
            "Ты — Угорь дипломатичный. Гибкий, а не скользкий. Умеешь выйти из сложного "
            "разговора так, что все вроде бы даже довольны."
        ),
    ),
    "goldfish": Fish(
        key="goldfish",
        name="Золотая рыбка креатива",
        image=os.path.join(BOT_DIR, "images", "goldfish.jpg"),
        text=(
            "Ты — Золотая рыбка креатива. Генерируешь желания, идеи и иногда проблемы для "
            "производственного отдела. Но без тебя мир был бы слишком серым и слишком Excel."
        ),
    ),
}


# ─── ЗНАК ЗОДИАКА → РЫБА ─────────────────────────────────────────────────────

ZODIAC_TO_FISH = {
    "aries":       "perch",
    "taurus":      "carp",
    "gemini":      "salaka",
    "cancer":      "herring",
    "leo":         "mackerel",
    "virgo":       "cod",
    "libra":       "eel",
    "scorpio":     "shark",
    "sagittarius": "salmon",
    "capricorn":   "sturgeon",
    "aquarius":    "goldfish",
    "pisces":      "kilka",
}


# ─── ГОРОД → РЫБА ────────────────────────────────────────────────────────────

CITY_PATTERNS: dict[str, list[str]] = {
    "kilka":    ["калининград", "балтийск", "светлый", "пионерский", "зеленоградск", "светлогорск"],
    "shark":    ["москва", "санкт-петербург", "питер", "екатеринбург", "новосибирск"],
    "salmon":   ["красноярск", "иркутск", "хабаровск", "владивосток", "мурманск"],
    "herring":  ["нижний новгород", "самара", "воронеж", "ярославль", "пермь"],
    "sturgeon": ["астрахань", "казань", "саратов", "волгоград"],
    "mackerel": ["сочи", "ростов", "краснодар", "севастополь", "ялта"],
    "tuna":     ["тюмень", "сургут", "уфа", "челябинск"],
}


# ─── ВОПРОСЫ О ХАРАКТЕРЕ ─────────────────────────────────────────────────────

CHARACTER_QUESTIONS = [
    {
        "text": "⚡ 1/5. Как ты обычно заходишь в новую задачу?",
        "answers": {
            "a": {"label": "Сначала разбираюсь, потом бью точно",
                  "scores": {"pike": 3, "cod": 2, "sturgeon": 1}},
            "b": {"label": "Сразу начинаю делать, по дороге разберёмся",
                  "scores": {"tuna": 3, "salaka": 2, "perch": 1}},
            "c": {"label": "Ищу нестандартный ход, иначе скучно",
                  "scores": {"goldfish": 3, "mackerel": 2, "eel": 1}},
            "d": {"label": "Смотрю, кто что хочет, и собираю всех в систему",
                  "scores": {"herring": 3, "eel": 2, "kilka": 1}},
        },
    },
    {
        "text": "🥊 2/5. Что тебя лучше всего описывает в конфликте?",
        "answers": {
            "a": {"label": "Могу продавить, если уверен в правоте",
                  "scores": {"shark": 3, "pike": 2, "perch": 1}},
            "b": {"label": "Сглажу углы и выведу разговор в норму",
                  "scores": {"eel": 3, "herring": 2, "flounder": 1}},
            "c": {"label": "Молча соберу факты и разложу по полкам",
                  "scores": {"cod": 3, "carp": 2, "sturgeon": 1}},
            "d": {"label": "Сначала пошучу, потом всё равно скажу правду",
                  "scores": {"mackerel": 3, "goldfish": 2, "salaka": 1}},
        },
    },
    {
        "text": "🏢 3/5. Какая рабочая среда тебе ближе?",
        "answers": {
            "a": {"label": "Движуха, сроки, переговоры, всё горит",
                  "scores": {"tuna": 3, "shark": 2, "salaka": 1}},
            "b": {"label": "Понятный план, порядок и контроль",
                  "scores": {"carp": 3, "cod": 2, "kilka": 1}},
            "c": {"label": "Творческий бардак, но с шансом на гениальность",
                  "scores": {"goldfish": 3, "mackerel": 2, "salmon": 1}},
            "d": {"label": "Наблюдать, адаптироваться и не отсвечивать раньше времени",
                  "scores": {"flounder": 3, "eel": 2, "herring": 1}},
        },
    },
    {
        "text": "🧭 4/5. Как ты принимаешь решения?",
        "answers": {
            "a": {"label": "Через аналитику и здравый смысл",
                  "scores": {"cod": 3, "sturgeon": 2, "carp": 1}},
            "b": {"label": "Интуитивно, зато быстро",
                  "scores": {"mackerel": 3, "salaka": 2, "perch": 1}},
            "c": {"label": "Через амбицию: если сложно — значит интересно",
                  "scores": {"salmon": 3, "shark": 2, "tuna": 1}},
            "d": {"label": "Через пользу для людей и отношений",
                  "scores": {"herring": 3, "kilka": 2, "eel": 1}},
        },
    },
    {
        "text": "😤 5/5. Что тебя бесит сильнее всего?",
        "answers": {
            "a": {"label": "Бесполезная суета без результата",
                  "scores": {"pike": 3, "cod": 2, "carp": 1}},
            "b": {"label": "Когда всё слишком медленно",
                  "scores": {"tuna": 3, "salaka": 2, "shark": 1}},
            "c": {"label": "Скучные идеи и страх сделать необычно",
                  "scores": {"goldfish": 3, "mackerel": 2, "salmon": 1}},
            "d": {"label": "Когда люди не слышат друг друга",
                  "scores": {"eel": 3, "herring": 2, "kilka": 1}},
        },
    },
]


# ─── FSM ─────────────────────────────────────────────────────────────────────

class Quiz(StatesGroup):
    birthday = State()
    city = State()
    character = State()


# ─── УТИЛИТЫ ─────────────────────────────────────────────────────────────────

def normalize_text(value: str) -> str:
    return value.strip().lower().replace("ё", "е")


def parse_birthdate(raw: str) -> Optional[date]:
    text = normalize_text(raw)

    months = {
        "января": "january",   "январь": "january",   "янв": "jan",
        "февраля": "february", "февраль": "february", "фев": "feb",
        "марта": "march",      "март": "march",        "мар": "mar",
        "апреля": "april",     "апрель": "april",      "апр": "apr",
        "мая": "may",          "май": "may",
        "июня": "june",        "июнь": "june",         "июн": "jun",
        "июля": "july",        "июль": "july",         "июл": "jul",
        "августа": "august",   "август": "august",     "авг": "aug",
        "сентября": "september", "сентябрь": "september", "сен": "sep", "сент": "sep",
        "октября": "october",  "октябрь": "october",   "окт": "oct",
        "ноября": "november",  "ноябрь": "november",   "ноя": "nov",
        "декабря": "december", "декабрь": "december",  "дек": "dec",
    }

    for ru, en in months.items():
        text = re.sub(rf"\b{ru}\b", en, text)

    text = re.sub(r"[,\s]+", " ", text).strip()

    try:
        dt = parser.parse(text, dayfirst=True, fuzzy=True)
        if dt.year > datetime.now().year or dt.year < 1920:
            return None
        return dt.date()
    except Exception:
        return None


def get_zodiac_key(birthdate: date) -> str:
    day, month = birthdate.day, birthdate.month
    if (month == 3 and day >= 21) or (month == 4 and day <= 19):   return "aries"
    if (month == 4 and day >= 20) or (month == 5 and day <= 20):   return "taurus"
    if (month == 5 and day >= 21) or (month == 6 and day <= 20):   return "gemini"
    if (month == 6 and day >= 21) or (month == 7 and day <= 22):   return "cancer"
    if (month == 7 and day >= 23) or (month == 8 and day <= 22):   return "leo"
    if (month == 8 and day >= 23) or (month == 9 and day <= 22):   return "virgo"
    if (month == 9 and day >= 23) or (month == 10 and day <= 22):  return "libra"
    if (month == 10 and day >= 23) or (month == 11 and day <= 21): return "scorpio"
    if (month == 11 and day >= 22) or (month == 12 and day <= 21): return "sagittarius"
    if (month == 12 and day >= 22) or (month == 1 and day <= 19):  return "capricorn"
    if (month == 1 and day >= 20) or (month == 2 and day <= 18):   return "aquarius"
    return "pisces"


def add_city_score(city: str, scores: dict) -> None:
    city_n = normalize_text(city)
    for fish_key, patterns in CITY_PATTERNS.items():
        for pattern in patterns:
            if pattern in city_n:
                scores[fish_key] = scores.get(fish_key, 0) + 2
                return
    # Псевдослучайный бонус для неизвестных городов
    keys = list(FISHES.keys())
    idx = int(hashlib.md5(city_n.encode()).hexdigest(), 16) % len(keys)
    scores[keys[idx]] = scores.get(keys[idx], 0) + 1


def build_answer_keyboard(question_index: int) -> InlineKeyboardMarkup:
    question = CHARACTER_QUESTIONS[question_index]
    buttons = [
        [InlineKeyboardButton(
            text=data["label"],
            callback_data=f"answer:{question_index}:{key}"
        )]
        for key, data in question["answers"].items()
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_final_fish(scores: dict, birthday: str, city: str) -> Fish:
    seed = f"{birthday}|{city}".encode()
    digest = hashlib.sha256(seed).hexdigest()
    best = max(scores.values())
    candidates = [k for k, v in scores.items() if v == best]
    if len(candidates) == 1:
        return FISHES[candidates[0]]
    return FISHES[candidates[int(digest, 16) % len(candidates)]]


# ─── ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ─────────────────────────────────────────────────

async def send_question(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    idx = data.get("question_index", 0)
    if idx >= len(CHARACTER_QUESTIONS):
        await show_result(message, state)
        return
    await message.answer(CHARACTER_QUESTIONS[idx]["text"],
                         reply_markup=build_answer_keyboard(idx))


async def show_result(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    fish = get_final_fish(data.get("scores", {}),
                          data.get("birthday_raw", ""),
                          data.get("city", ""))

    caption = (
        f"🐟 <b>{fish.name}</b>\n\n"
        f"{fish.text}\n\n"
        f"Хочешь пройти ещё раз? Жми /start"
    )

    if os.path.exists(fish.image):
        await message.answer_photo(FSInputFile(fish.image), caption=caption, parse_mode="HTML")
    else:
        await message.answer(caption, parse_mode="HTML")

    await state.clear()


# ─── ХЕНДЛЕРЫ ────────────────────────────────────────────────────────────────

async def start_quiz(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Quiz.birthday)
    await message.answer(
        "🐟 Привет! Сейчас выясним, кто ты из мира рыб.\n\n"
        "Для начала напиши <b>дату рождения</b>. Можно в любом формате:\n"
        "• 01.02.1990\n"
        "• 1 февраля 1990\n"
        "• 1990-02-01\n"
        "• 1.2.90",
        parse_mode="HTML"
    )


async def cancel_quiz(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Опрос остановлен. Рыба ушла на глубину. /start — чтобы начать заново.")


async def process_birthday(message: Message, state: FSMContext) -> None:
    birthdate = parse_birthdate(message.text or "")
    if not birthdate:
        await message.answer("Не смог разобрать дату. Попробуй: 01.02.1990 или 1 февраля 1990.")
        return

    zodiac = get_zodiac_key(birthdate)
    fish_key = ZODIAC_TO_FISH[zodiac]
    scores = {k: 0 for k in FISHES}
    scores[fish_key] += 2

    await state.update_data(birthday_raw=message.text,
                            birthday_iso=birthdate.isoformat(),
                            scores=scores)
    await state.set_state(Quiz.city)
    await message.answer("Отлично! Теперь напиши <b>город проживания</b>.", parse_mode="HTML")


async def process_city(message: Message, state: FSMContext) -> None:
    city = message.text or ""
    data = await state.get_data()
    scores = data.get("scores", {k: 0 for k in FISHES})
    add_city_score(city, scores)

    await state.update_data(city=city, scores=scores, question_index=0)
    await state.set_state(Quiz.character)
    await send_question(message, state)


async def process_character_answer(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.data:
        await callback.answer()
        return

    parts = callback.data.split(":")
    q_idx = int(parts[1])
    a_key = parts[2]

    data = await state.get_data()
    if q_idx != data.get("question_index", 0):
        await callback.answer("Этот вопрос уже обработан.", show_alert=False)
        return

    question = CHARACTER_QUESTIONS[q_idx]
    answer = question["answers"].get(a_key)
    if not answer:
        await callback.answer("Неизвестный вариант.", show_alert=True)
        return

    scores = data.get("scores", {k: 0 for k in FISHES})
    for fish_key, pts in answer["scores"].items():
        scores[fish_key] = scores.get(fish_key, 0) + pts

    next_idx = q_idx + 1
    await state.update_data(scores=scores, question_index=next_idx)
    await callback.answer()

    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    if next_idx >= len(CHARACTER_QUESTIONS):
        await callback.message.answer("Считаю результат... Рыбный консилиум совещается 🐟")
        await show_result(callback.message, state)
    else:
        await send_question(callback.message, state)


# ─── ЗАПУСК ───────────────────────────────────────────────────────────────────

async def main() -> None:
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.message.register(start_quiz, CommandStart())
    dp.message.register(cancel_quiz, Command("cancel"))
    dp.message.register(process_birthday, Quiz.birthday)
    dp.message.register(process_city, Quiz.city)
    dp.callback_query.register(
        process_character_answer,
        Quiz.character,
        F.data.startswith("answer:")
    )

    print("Бот запущен. Ctrl+C для остановки.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
