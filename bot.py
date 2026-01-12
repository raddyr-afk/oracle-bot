from telegram.ext import Updater, CommandHandler
from datetime import date
import random
import json
import os

TOKEN = "ТУТ_ТВОЙ_ТОКЕН"

ANSWERS_FILE = "answers.txt"
STATE_FILE = "state.json"


def load_answers():
    with open(ANSWERS_FILE, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def load_state():
    if not os.path.exists(STATE_FILE):
        return {}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def start(update, context):
    context.bot.send_message(
        chat_id=update.effective_chat.id,
        message_thread_id=update.message.message_thread_id,
        text="🔮 Я на связи. Напиши /oracle"
    )


def oracle(update, context):
    user = update.effective_user
    chat_id = update.effective_chat.id
    thread_id = update.message.message_thread_id  # ВАЖНО
    user_id = str(user.id)
    today = str(date.today())

    answers = load_answers()
    state = load_state()

    if user_id not in state:
        state[user_id] = {
            "last_date": "",
            "used": []
        }

    user_state = state[user_id]

    mention = f"<a href='tg://user?id={user.id}'>{user.first_name}</a>"

    # Уже получал сегодня
    if user_state["last_date"] == today:
        context.bot.send_message(
            chat_id=chat_id,
            message_thread_id=thread_id,
            text=f"{mention}, сегодня ты уже получил(а) предсказание 🔮\nПриходи завтра.",
            parse_mode="HTML"
        )
        return

    # Доступные предсказания
    available = [
        i for i in range(len(answers))
        if i not in user_state["used"]
    ]

    # Если всё использовали — сбрасываем
    if not available:
        user_state["used"] = []
        available = list(range(len(answers)))

    choice = random.choice(available)
    user_state["used"].append(choice)
    user_state["last_date"] = today

    save_state(state)

    context.bot.send_message(
        chat_id=chat_id,
        message_thread_id=thread_id,
        text=f"{mention}, {answers[choice]}",
        parse_mode="HTML"
    )


print("Бот жив")

updater = Updater(TOKEN, use_context=True)
dp = updater.dispatcher

dp.add_handler(CommandHandler("start", start))
dp.add_handler(CommandHandler("oracle", oracle))

updater.start_polling()
updater.idle()
