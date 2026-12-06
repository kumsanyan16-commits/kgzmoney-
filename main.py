import telebot
from telebot import types
import time

TOKEN = 9277095183:AAGMuE2ukpEsp9vTVxREwqD2V7cl-pb1ALg 
bot = telebot.TeleBot(TOKEN)

users = {}

def get_user(user_id):
    if user_id not in users:
        users[user_id] = {"coins": 0, "energy": 100, "refs": 0, "last": time.time(), "name": "Колдонуучу"}
    return users[user_id]

def check_energy(user_id):
    u = get_user(user_id)
    now = time.time()
    if now - u["last"] >= 3600:
        u["energy"] = 100
        u["last"] = now
    return u

def menu(user_id):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(f"⚡ Басуу (-1 энергия)", callback_data="tap"))
    kb.add(types.InlineKeyboardButton(f"👥 Реферал", callback_data="ref"))
    kb.add(types.InlineKeyboardButton(f"🏆 Тыйын боюнча Топ", callback_data="top_coins"))
    kb.add(types.InlineKeyboardButton(f"👥 Реферал боюнча Топ", callback_data="top_refs"))
    return kb

def text_info(user_id):
    u = check_energy(user_id)
    left = int(3600 - (time.time() - u["last"]))
    if left < 0: left = 0
    m = left // 60
    s = left % 60
    sorted_refs = sorted(users.items(), key=lambda x: x[1]["refs"], reverse=True)
    my_rank = 1
    for i, (uid, _) in enumerate(sorted_refs, 1):
        if uid == user_id:
            my_rank = i
            break
    return f"💰 Тыйын: {u['coins']}\n⚡ Энергия: {u['energy']}/100\n⏳ Кийинки толуу: {m}:{s:02d} дан кийин\n👥 Реферал: {u['refs']}\n🏆 Реферал боюнча ордуң: {my_rank}-орун"

def get_top_coins():
    sorted_users = sorted(users.items(), key=lambda x: x[1]["coins"], reverse=True)
    text = "🏆 ТЫЙЫН БОЮНЧА ТОП 10:\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, (uid, u) in enumerate(sorted_users[:10], 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} {u['name']} - {u['coins']} 💰\n"
    return text

def get_top_refs():
    sorted_users = sorted(users.items(), key=lambda x: x[1]["refs"], reverse=True)
    text = "👥 РЕФЕРАЛ БОЮНЧА ТОП 10:\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, (uid, u) in enumerate(sorted_users[:10], 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} {u['name']} - {u['refs']} дос\n"
    return text

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    u = get_user(user_id)
    u["name"] = message.from_user.first_name
    args = message.text.split()
    if len(args) > 1:
        try:
            ref_id = int(args[1])
            if ref_id != user_id and ref_id in users:
                users[ref_id]["coins"] += 10
                users[ref_id]["refs"] += 1
                bot.send_message(ref_id, "🎉 Жаңы реферал! +10 тыйын алдың!")
        except:
            pass
    bot.send_message(user_id, f"Салам! ⚡ Басуу оюнуна кош келдиң!\n\n{text_info(user_id)}", reply_markup=menu(user_id))

@bot.message_handler(commands=['top'])
def top_cmd(message):
    bot.send_message(message.chat.id, get_top_refs())

@bot.callback_query_handler(func=lambda c: True)
def buttons(call):
    user_id = call.message.chat.id
    u = check_energy(user_id)
    if call.data == "tap":
        if u["energy"] > 0:
            u["coins"] += 1
            u["energy"] -= 1
            bot.answer_callback_query(call.id, "+1 💰")
        else:
            bot.answer_callback_query(call.id, "Энергия бүттү! 1 саат күт! 🔋", show_alert=True)
    elif call.data == "ref":
        link = f"https://t.me/{bot.get_me().username}?start={user_id}"
        bot.send_message(user_id, f"Сенин реферал шилтемең:\n{link}\n\nДосуң кирсе +10 тыйын аласың!")
        return
    elif call.data == "top_coins":
        bot.send_message(user_id, get_top_coins())
        return
    elif call.data == "top_refs":
        bot.send_message(user_id, get_top_refs())
        return
    try:
        bot.edit_message_text(f"{text_info(user_id)}\n\nБаса бер! 👇", user_id, call.message.message_id, reply_markup=menu(user_id))
    except:
        pass

bot.infinity_polling()
