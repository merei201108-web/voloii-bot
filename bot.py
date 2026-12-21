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
GROUP_ID = -1005637028049

bot = Bot(token=TOKEN)
dp = Dispatcher()

DATA_FILE = "balance.json"
COOLDOWN_FILE = "cooldowns.json"
WORK_COOLDOWN = 1800
BONUS_COOLDOWN = 86400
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
        data[uid] = {"balance": 0, "bank": 0, "warns": [], "messages": []}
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

def add_message_stat(user_id, name=None):
    u = get_user(user_id)
    if name:
        u["name"] = name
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
        "Для ознакомления с командами напиши \"/help\"\n\n"
        "Если хотите подать заявку в администрацию, введите команду /application"
    )

@dp.message(Command("application", "заявка"))
async def application(message: Message):
    await message.answer(
        "📝 Заявка в администрацию:\n\n"
        "1. Возраст. Сколько вам полных лет?\n"
        "2. Опыт. Был ли у вас опыт администрирования?\n"
        "3. Мотивация. Почему хотите стать администратором нашего проекта?\n"
        "4. Свободное время. Сколько времени в день/неделю готовы уделять проекту? Можете указать расписание.\n"
        "5. Взгляды на проект. Каким видите проект в будущем? Что хотели бы улучшить или добавить?\n"
        "6. Личные качества. Какие ваши качества помогут в работе администрации?\n"
        "7. Конфликты. Как будете решать конфликтные ситуации между участниками?\n\n"
        "Напишите ответы одним сообщением."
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
        "/work — работа (раз в 30 мин)\n"
        "/bonus — ежедневный бонус (20 перышек)\n"
        "/case — кейс (1–15 перышек)\n"
        "/rest — рест (200 перышек)\n"
        "/protect_week — защита на неделю (70)\n"
        "/protect_month — защита на месяц (500)\n"
        "/rob ID — ограбить (до 25)\n"
        "/give ID СУММА — перевести\n\n"
        "/top или /топ — топ по перышкам\n"
        "/top_chat или /топчат — топ по сообщениям\n"
        "/stats или /статы — статистика\n"
        "/duel ID ставка или /дуэль — дуэль\n"
        "/coinflip ставка или /монетка — орёл/решка\n"
        "/dice ставка или /кубик — кубик\n"
        "/quest или /задание — ежедневное задание\n"
        "/report ID причина или /жалоба — жалоба\n"
        "/bank сумма или /банк — банк\n"
        "/loan сумма или /кредит — кредит\n"
        "/meme или /мем — мем\n"
        "/quote или /цитата — цитата\n"
        "/say текст или /скажи — повторить текст\n"
    )

@dp.message(Command("profile"))
async def profile(message: Message):
    uid = message.from_user.id
    name = message.from_user.first_name
    bal = get_balance(uid)
    bank = get_user(uid).get("bank", 0)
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
        f"🏦 В банке: {bank}\n"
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
        "1. Рест — 200 перышек (/rest)\n"
        "2. Защита на неделю — 70 перышек (/protect_week)\n"
        "3. Защита на месяц — 500 перышек (/protect_month)\n"
        "4. Кейсы — 1–15 перышек (/case)"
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
    await message.answer(
        f"💼 Ты поработал и заработал {earn} перышек!\n"
        f"🪶 Баланс: {get_balance(message.from_user.id)} перышек"
    )

@dp.message(Command("bonus"))
async def bonus(message: Message):
    uid = str(message.from_user.id)
    cooldowns = load_cooldowns()
    now = time.time()
    bonus_key = f"bonus_{uid}"
    if bonus_key in cooldowns and now - cooldowns[bonus_key] < BONUS_COOLDOWN:
        left = int(BONUS_COOLDOWN - (now - cooldowns[bonus_key]))
        hours, rem = divmod(left, 3600)
        mins, secs = divmod(rem, 60)
        await message.answer(f"⏳ Бонус уже получен. Жди {hours} ч {mins} мин.")
        return
    amount = 20
    add_balance(message.from_user.id, amount)
    cooldowns[bonus_key] = now
    save_cooldowns(cooldowns)
    await message.answer(
        f"🎁 Ежедневный бонус: +{amount} перышек!\n"
        f"🪶 Баланс: {get_balance(message.from_user.id)} перышек"
    )

@dp.message(Command("case"))
async def case(message: Message):
    price = 5
    if not spend_balance(message.from_user.id, price):
        await message.answer(f"❌ Недостаточно перышек. Кейс стоит {price} перышек.")
        return
    reward = random.randint(1, 15)
    add_balance(message.from_user.id, reward)
    await message.answer(
        f"🎁 Ты открыл кейс за {price} перышек и получил {reward} перышек!\n"
        f"🪶 Баланс: {get_balance(message.from_user.id)} перышек"
    )

@dp.message(Command("rest"))
async def rest(message: Message):
    price = 200
    if not spend_balance(message.from_user.id, price):
        await message.answer(f"❌ Недостаточно перышек. Рест стоит {price} перышек.")
        return
    await message.answer(
        f"✅ Ты купил рест на неопределённый срок! Списано {price} перышек.\n"
        f"🪶 Баланс: {get_balance(message.from_user.id)} перышек"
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
    await message.answer(
        f"🛡️ Ты купил защиту от чистки на неделю!\n"
        f"Списано {price} перышек.\n"
        f"🪶 Баланс: {get_balance(message.from_user.id)} перышек"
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
    await message.answer(
        f"🛡️ Ты купил защиту от чистки на месяц!\n"
        f"Списано {price} перышек.\n"
        f"🪶 Баланс: {get_balance(message.from_user.id)} перышек"
    )


@dp.message(Command("rob"))
async def rob(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ Используй так: /rob ID")
        return
    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer("❌ ID должен быть числом.")
        return
    if target_id == message.from_user.id:
        await message.answer("❌ Нельзя грабить себя.")
        return
    target_bal = get_balance(target_id)
    if target_bal <= 0:
        await message.answer("❌ У этого участника нет перышек.")
        return
    max_steal = min(25, target_bal)
    steal = random.randint(1, max_steal)
    if random.random() < 0.3:
        fine = min(steal, get_balance(message.from_user.id))
        if fine > 0:
            spend_balance(message.from_user.id, fine)
            add_balance(target_id, fine)
        await message.answer(
            f"🚨 Вас поймали! Штраф {fine} перышек в пользу другого участника."
        )
    else:
        spend_balance(target_id, steal)
        add_balance(message.from_user.id, steal)
        await message.answer(
            f"💰 Ты ограбил участника и забрал {steal} перышек!\n"
            f"🪶 Твой баланс: {get_balance(message.from_user.id)} перышек"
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

@dp.message(Command("top", "топ"))
async def top(message: Message):
    data = load_data()
    users = [(uid, u.get("balance", 0), u.get("name", f"ID {uid}")) for uid, u in data.items()]
    users.sort(key=lambda x: x[1], reverse=True)
    lines = []
    for i, (uid, bal, name) in enumerate(users[:10], 1):
        lines.append(f"{i}. {name} — {bal} перышек")
        await message.answer("🏆 Топ-10 по перышкам:\n" + ("\n".join(lines) if lines else "Пока пусто"))

   
@dp.message(Command("top_chat", "топчат"))
async def top_chat(message: Message):
    data = load_data()
    users = []
    now = time.time()
    for uid, u in data.items():
        week = sum(1 for t in u.get("messages", []) if t >= now - 7 * 24 * 60 * 60)
        name = u.get("name", f"ID {uid}")
        users.append((uid, week, name))
    users.sort(key=lambda x: x[1], reverse=True)
    lines = [f"{i}. {name} — {cnt} сообщений" for i, (uid, cnt, name) in enumerate(users[:10], 1)]
    await message.answer("💬 Топ-10 за неделю:\n" + ("\n".join(lines) if lines else "Пока пусто"))
@dp.message(Command("stats", "статы"))
async def stats(message: Message):
    data = load_data()
    total_users = len(data)
    total_bal = sum(u.get("balance", 0) for u in data.values())
    total_msgs = sum(len(u.get("messages", [])) for u in data.values())
    await message.answer(
        f"📊 Статистика бота:\n"
        f"👥 Пользователей: {total_users}\n"
        f"🪶 Всего перышек: {total_bal}\n"
        f"💬 Всего сообщений: {total_msgs}"
    )

@dp.message(Command("duel", "дуэль"))
async def duel(message: Message):
    args = message.text.split()
    if len(args) < 3:
        await message.answer("❌ Используй: /duel ID ставка")
        return
    try:
        opponent_id = int(args[1])
        bet = int(args[2])
    except ValueError:
        await message.answer("❌ ID и ставка должны быть числами.")
        return
    if opponent_id == message.from_user.id:
        await message.answer("❌ Нельзя дуэлиться с собой.")
        return
    if bet <= 0:
        await message.answer("❌ Ставка должна быть больше 0.")
        return
    if get_balance(message.from_user.id) < bet:
        await message.answer("❌ У тебя недостаточно перышек.")
        return
    if get_balance(opponent_id) < bet:
        await message.answer("❌ У соперника недостаточно перышек.")
        return
    if random.random() < 0.5:
        spend_balance(opponent_id, bet)
        add_balance(message.from_user.id, bet)
        await message.answer(f"⚔️ Ты победил в дуэли и забрал {bet} перышек!")
    else:
        spend_balance(message.from_user.id, bet)
        add_balance(opponent_id, bet)
        await message.answer(f"⚔️ Ты проиграл дуэль и потерял {bet} перышек.")

@dp.message(Command("coinflip", "монетка"))
async def coinflip(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ Используй: /coinflip ставка")
        return
    try:
        bet = int(args[1])
    except ValueError:
        await message.answer("❌ Ставка должна быть числом.")
        return
    if bet <= 0:
        await message.answer("❌ Ставка должна быть больше 0.")
        return
    if not spend_balance(message.from_user.id, bet):
        await message.answer("❌ Недостаточно перышек.")
        return
    if random.random() < 0.5:
        add_balance(message.from_user.id, bet * 2)
        await message.answer(f"🪙 Орёл! Ты выиграл {bet * 2} перышек!")
    else:
        await message.answer(f"🪙 Решка! Ты потерял {bet} перышек.")

@dp.message(Command("dice", "кубик"))
async def dice(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ Используй: /dice ставка")
        return
    try:
        bet = int(args[1])
    except ValueError:
        await message.answer("❌ Ставка должна быть числом.")
        return
    if bet <= 0:
        await message.answer("❌ Ставка должна быть больше 0.")
        return
    if not spend_balance(message.from_user.id, bet):
        await message.answer("❌ Недостаточно перышек.")
        return
    roll = random.randint(1, 6)
    if roll >= 4:
        add_balance(message.from_user.id, bet * 2)
        await message.answer(f"🎲 Выпало {roll}! Ты выиграл {bet * 2} перышек!")
    else:
        await message.answer(f"🎲 Выпало {roll}. Ты потерял {bet} перышек.")

@dp.message(Command("quest", "задание"))
async def quest(message: Message):
    uid = str(message.from_user.id)
    cooldowns = load_cooldowns()
    now = time.time()
    quest_key = f"quest_{uid}"
    if quest_key in cooldowns and now - cooldowns[quest_key] < 86400:
        left = int(86400 - (now - cooldowns[quest_key]))
        hours, rem = divmod(left, 3600)
        mins, _ = divmod(rem, 60)
        await message.answer(f"⏳ Задание уже выполнено. Жди {hours} ч {mins} мин.")
        return
    reward = 15
    add_balance(message.from_user.id, reward)
    cooldowns[quest_key] = now
    save_cooldowns(cooldowns)
    await message.answer(f"🎯 Ежедневное задание выполнено! +{reward} перышек.")

@dp.message(Command("report", "жалоба"))
async def report(message: Message):
    args = message.text.split(maxsplit=2)
    if len(args) < 2:
        await message.answer("❌ Используй: /report ID причина")
        return
    await bot.send_message(
        ADMIN_ID,
        f"🚨 Жалоба от {message.from_user.id}:\n{message.text}"
    )
    await message.answer("✅ Жалоба отправлена админу.")


@dp.message(Command("bank", "банк"))
async def bank(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ Используй: /bank сумма или /bank снять")
        return
    if args[1] == "снять":
        u = get_user(message.from_user.id)
        amount = u.get("bank", 0)
        if amount <= 0:
            await message.answer("❌ В банке пусто.")
            return
        u["bank"] = 0
        u["balance"] = u.get("balance", 0) + amount
        update_user(message.from_user.id, u)
        await message.answer(f"✅ Снято {amount} перышек из банка.")
        return
    try:
        amount = int(args[1])
    except ValueError:
        await message.answer("❌ Сумма должна быть числом.")
        return
    if amount <= 0:
        await message.answer("❌ Сумма должна быть больше 0.")
        return
    if not spend_balance(message.from_user.id, amount):
        await message.answer("❌ Недостаточно перышек.")
        return
    u = get_user(message.from_user.id)
    u["bank"] = u.get("bank", 0) + amount
    update_user(message.from_user.id, u)
    await message.answer(f"🏦 Ты положил {amount} перышек в банк.")

@dp.message(Command("loan", "кредит"))
async def loan(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ Используй: /loan сумма")
        return
    try:
        amount = int(args[1])
    except ValueError:
        await message.answer("❌ Сумма должна быть числом.")
        return
    if amount <= 0:
        await message.answer("❌ Сумма должна быть больше 0.")
        return
    add_balance(message.from_user.id, amount)
    await message.answer(f"💳 Ты взял кредит {amount} перышек. Не забудь вернуть!")

@dp.message(Command("meme", "мем"))
async def meme(message: Message):
    memes = [
        "😂 Когда бот выдал бонус, а ты уже потратил.",
        "🤣 Перышки есть — ума не надо.",
        "😅 Работа раз в 30 минут — жизнь удалась.",
        "😎 Я не жадный, я экономный.",
    ]
    await message.answer(random.choice(memes))

@dp.message(Command("quote", "цитата"))
async def quote(message: Message):
    quotes = [
        "«Кто рано встаёт, тот получает бонус.»",
        "«Перышки — не главное, главное — их количество.»",
        "«Не грабь соседа, если сам не хочешь быть ограбленным.»",
    ]
    await message.answer(random.choice(quotes))

@dp.message(Command("say", "скажи"))
async def say(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Используй: /say текст")
        return
    await message.answer(args[1])

@dp.message(Command("roles", "роли"))
async def roles(message: Message):
    await message.answer(
        "🎭 Доступные роли:\n"
        "• Участник — по умолчанию\n"
        "• VIP — 75 перышек (/role)"
    )

@dp.message(Command("setrole", "выдать_роль"))
async def setrole(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Только для админа.")
        return
    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await message.answer("❌ Используй: /setrole ID роль")
        return
    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer("❌ ID должен быть числом.")
        return
    role = args[2]
    u = get_user(target_id)
    u["role"] = role
    update_user(target_id, u)
    await message.answer(f"✅ Пользователю {target_id} выдана роль: {role}")

@dp.message()
async def all_messages(message: Message):
    # 1. Команды со слэшем — их обрабатывают хендлеры выше
    if message.text and message.text.startswith("/"):
        return

    # 2. Русские команды без слэша (работают и в группе, и в ЛС)
    if message.text:
        txt = message.text.strip().lower()
        if txt == "работа":
            await work(message)
            return
        if txt == "заявка":
            await application(message)
            return
        if txt == "бонус":
            await bonus(message)
            return
        if txt == "профиль":
            await profile(message)
            return
        if txt == "магазин":
            await shop(message)
            return
        if txt in ("баланс", "перышки", "монеты"):
            await coin(message)
            return
        if txt == "кейс":
            await case(message)
            return
        if txt == "рест":
            await rest(message)
            return
        if txt == "топ":
            await top(message)
            return
        if txt in ("статы", "статистика"):
            await stats(message)
            return
        if txt == "жалоба":
            await report(message)
            return
        if txt == "мем":
            await meme(message)
            return
        if txt == "цитата":
            await quote(message)
            return
        if txt in ("помощь", "справка"):
            await help_cmd(message)
            return
        if txt == "банк":
            await bank(message)
            return
        if txt == "кредит":
            await loan(message)
            return
        if txt == "дуэль":
            await duel(message)
            return
        if txt == "монетка":
            await coinflip(message)
            return
        if txt == "кубик":
            await dice(message)
            return
        if txt == "задание":
            await quest(message)
            return

    # 3. Ответ админа через Reply на пересланное сообщение
    if message.from_user.id == ADMIN_ID and message.reply_to_message:
        replied_id = message.reply_to_message.message_id
        user_id = MESSAGE_MAP.get(replied_id)
        if user_id:
            if message.text:
                await bot.send_message(user_id, message.text)
                await message.answer("✅ Ответ отправлен пользователю!")
            else:
                await message.answer("⚠️ Можно отвечать только текстом.")
        return

    # 4. Личные сообщения от обычных пользователей — пересылаем админу и в группу
    if message.chat.type == "private" and message.from_user.id != ADMIN_ID:
        add_message_stat(message.from_user.id, message.from_user.first_name)
        sent_admin = await message.forward(ADMIN_ID)
        MESSAGE_MAP[sent_admin.message_id] = message.from_user.id
        try:
            sent_group = await message.forward(GROUP_ID)
            MESSAGE_MAP[sent_group.message_id] = message.from_user.id
        except Exception as e:
            print("Ошибка пересылки в группу:", e)
        await message.answer("Сообщение отправлено ✅")
        return

    # 5. В группах — только статистика, без ответа на обычные сообщения
    if message.chat.type != "private":
        add_message_stat(message.from_user.id)
        return

from aiohttp import web

async def handle(request):
    return web.Response(text="Bot is alive")

async def start_webserver():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 8000)))
    await site.start()

async def main():
    await start_webserver()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())