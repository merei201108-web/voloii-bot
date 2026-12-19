import asyncio
import json
import os
import random
import time
from datetime import datetime
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

TOKEN = "9210028037:AAGVbp7JdkHXggJ3PdwF-u992Ez5iEuqeWY"
ADMIN_ID = 8329880089
GROUP_ID = -1005637028049  # ID группы админов

bot = Bot(token=TOKEN)
dp = Dispatcher()

DATA_FILE = "balance.json"
COOLDOWN_FILE = "cooldowns.json"
WORK_COOLDOWN = 1800
MESSAGE_MAP = {}

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_cooldowns():
    if not os.path.exists(COOLDOWN_FILE):
        return {}
    with open(COOLDOWN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_cooldowns(data):
    with open(COOLDOWN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(user_id):
    data = load_data()
    uid = str(user_id)
    if uid not in data:
        data[uid] = {"balance": 0, "warns": [], "messages": []}
        save_data(data)
    return data[uid]

def update_user(user_id, user_data):
    data = load_data()
    data[str(user_id)] = user_data
    save_data(data)

def get_balance(user_id):
    return get_user(user_id).get("balance", 0)

def add_balance(user_id, amount):
    u = get_user(user_id)
    u["balance"] = u.get("balance", 0) + amount
    update_user(user_id, u)

def spend_balance(user_id, amount):
    u = get_user(user_id)
    if u.get("balance", 0) < amount:
        return False
    u["balance"] -= amount
    update_user(user_id, u)
    return True

def transfer_balance(from_id, to_id, amount):
    if from_id == to_id:
        return "self"
    if amount <= 0:
        return "invalid"
    if get_balance(from_id) < amount:
        return "no_money"
    spend_balance(from_id, amount)
    add_balance(to_id, amount)
    return "ok"

def add_warn(user_id, reason="Без причины"):
    u = get_user(user_id)
    u["warns"].append({
        "reason": reason,
        "time": datetime.now().strftime("%d.%m.%Y %H:%M")
    })
    update_user(user_id, u)

def add_message_stat(user_id):
    u = get_user(user_id)
    u["messages"].append(time.time())
    month_ago = time.time() - 30 * 24 * 60 * 60
    u["messages"] = [t for t in u["messages"] if t >= month_ago]
    update_user(user_id, u)

def count_messages(user_id):
    u = get_user(user_id)
    now = time.time()
    msgs = u.get("messages", [])
    day = sum(1 for t in msgs if t >= now - 24 * 60 * 60)
    week = sum(1 for t in msgs if t >= now - 7 * 24 * 60 * 60)
    month = sum(1 for t in msgs if t >= now - 30 * 24 * 60 * 60)
    return day, week, month, len(msgs)

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Здравствуй! Это бот Voloii flood.\n"
        "Напиши мне, что ты хочешь?\n"
        "Рест\\Жалоба\\Вступление\n"
        "Для ознакомления с командами напиши \"/help\""
    )

@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "📌 Доступные команды:\n"
        "/start — приветствие\n"
        "/help — справка\n"
        "/profile — профиль\n"
        "/shop — магазин\n"
        "/coin — баланс перышек\n"
        "/work — работа (1–30 перышек, раз в 30 мин)\n"
        "/case — кейс (1–15 перышек)\n"
        "/rest — рест на неопр. срок (200 перышек)\n"
        "/protect_week — защита от чистки на неделю (70 перышек)\n"
        "/protect_month — защита от чистки на месяц (500 перышек)\n"
        "/give ID СУММА — перевести перышки"
    )

@dp.message(Command("profile"))
async def profile(message: Message):
    uid = message.from_user.id
    name = message.from_user.first_name
    bal = get_balance(uid)
    day, week, month, total = count_messages(uid)
    warns = get_user(uid).get("warns", [])
    warns_text = "нет" if not warns else "\n".join(
        f"• {w['reason']} ({w['time']})" for w in warns
    )
    protect_until = get_user(uid).get("protect_until", 0)
    if protect_until > time.time():
        left = int(protect_until - time.time())
        days, secs = divmod(left, 86400)
        protect_text = f"🛡️ Защита активна ещё {days} дн."
    else:
        protect_text = "🛡️ Защиты нет"
    await message.answer(
        f"👤 Профиль: {name}\n"
        f"🪶 Перышек: {bal}\n"
        f"{protect_text}\n\n"
        f"💬 Сообщений:\n"
        f"  За день: {day}\n"
        f"  За неделю: {week}\n"
        f"  За месяц: {month}\n"
        f"  Всего: {total}\n\n"
        f"⚠️ Варны ({len(warns)}):\n{warns_text}"
    )

@dp.message(Command("shop"))
async def shop(message: Message):
    await message.answer(
        "🛒 Магазин:\n"
        "1. Рест на неопределённый срок — 200 перышек\n"
        "2. Защита от чистки на неделю — 70 перышек\n"
        "3. Защита от чистки на месяц — 500 перышек\n"
        "4. Работа — 1–30 перышек\n"
        "5. Кейсы — 1–15 перышек\n\n"
        "Купить: /rest, /protect_week, /protect_month"
    )

@dp.message(Command("coin"))
async def coin(message: Message):
    bal = get_balance(message.from_user.id)
    await message.answer(f"🪶 Твой баланс: {bal} перышек.")

@dp.message(Command("work"))
async def work(message: Message):
    uid = str(message.from_user.id)
    cooldowns = load_cooldowns()
    now = time.time()
    if uid in cooldowns and now - cooldowns[uid] < WORK_COOLDOWN:
        left = int(WORK_COOLDOWN - (now - cooldowns[uid]))
        mins, secs = divmod(left, 60)
        await message.answer(f"⏳ Подожди ещё {mins} мин {secs} сек.")
        return
    earn = random.randint(1, 30)
    add_balance(message.from_user.id, earn)
    cooldowns[uid] = now
    save_cooldowns(cooldowns)
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"💼 Ты поработал и заработал {earn} перышек!\n"
        f"🪶 Баланс: {bal} перышек"
    )

@dp.message(Command("case"))
async def case(message: Message):
    price = 5
    if not spend_balance(message.from_user.id, price):
        await message.answer(f"❌ Недостаточно перышек. Кейс стоит {price} перышек.")
        return
    reward = random.randint(1, 15)
    add_balance(message.from_user.id, reward)
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"🎁 Ты открыл кейс за {price} перышек и получил {reward} перышек!\n"
        f"🪶 Баланс: {bal} перышек"
    )

@dp.message(Command("rest"))
async def rest(message: Message):
    price = 200
    if not spend_balance(message.from_user.id, price):
        await message.answer(f"❌ Недостаточно перышек. Рест стоит {price} перышек.")
        return
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"✅ Ты купил рест на неопределённый срок! Списано {price} перышек.\n"
        f"🪶 Баланс: {bal} перышек"
    )

@dp.message(Command("protect_week"))
async def protect_week(message: Message):
    price = 70
    if not spend_balance(message.from_user.id, price):
        await message.answer(f"❌ Недостаточно перышек. Защита на неделю стоит {price} перышек.")
        return
    u = get_user(message.from_user.id)
    u["protect_until"] = time.time() + 7 * 24 * 60 * 60
    update_user(message.from_user.id, u)
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"🛡️ Ты купил защиту от чистки на неделю!\n"
        f"Списано {price} перышек.\n"
        f"🪶 Баланс: {bal} перышек"
    )

@dp.message(Command("protect_month"))
async def protect_month(message: Message):
    price = 500
    if not spend_balance(message.from_user.id, price):
        await message.answer(f"❌ Недостаточно перышек. Защита на месяц стоит {price} перышек.")
        return
    u = get_user(message.from_user.id)
    u["protect_until"] = time.time() + 30 * 24 * 60 * 60
    update_user(message.from_user.id, u)
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"🛡️ Ты купил защиту от чистки на месяц!\n"
        f"Списано {price} перышек.\n"
        f"🪶 Баланс: {bal} перышек"
    )

@dp.message(Command("give"))
async def give(message: Message):
    args = message.text.split()
    if len(args) < 3:
        await message.answer("❌ Используй так: /give ID 10")
        return
    try:
        to_id = int(args[1])
        amount = int(args[2])
    except ValueError:
        await message.answer("❌ ID и сумма должны быть числами.")
        return
    result = transfer_balance(message.from_user.id, to_id, amount)
    if result == "self":
        await message.answer("❌ Нельзя переводить самому себе.")
    elif result == "invalid":
        await message.answer("❌ Сумма должна быть больше 0.")
    elif result == "no_money":
        await message.answer("❌ Недостаточно перышек для перевода.")
    else:
        await message.answer(
            f"✅ Ты перевёл {amount} перышек пользователю {to_id}!\n"
            f"🪶 Твой баланс: {get_balance(message.from_user.id)} перышек"
        )

@dp.message()
async def all_messages(message: Message):
    add_message_stat(message.from_user.id)

    # Админ отвечает (Reply) — и в ЛС, и в группе
    if message.from_user.id == ADMIN_ID and message.reply_to_message:
        replied_id = message.reply_to_message.message_id
        user_id = MESSAGE_MAP.get(replied_id)
        if user_id:
            await bot.send_message(user_id, message.text)
            await message.answer("✅ Ответ отправлен пользователю!")
        else:
            await message.answer("⚠️ Не удалось найти пользователя для ответа.")
        return

    # Только личные сообщения от обычных пользователей
    if message.chat.type == "private" and message.from_user.id != ADMIN_ID:
        sent_admin = await message.forward(ADMIN_ID)
        MESSAGE_MAP[sent_admin.message_id] = message.from_user.id
        try:
            sent_group = await message.forward(GROUP_ID)
            MESSAGE_MAP[sent_group.message_id] = message.from_user.id
        except Exception as e:
            print("Ошибка пересылки в группу:", e)
        await message.answer("Сообщение отправлено ✅")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
