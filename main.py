import telebot
import os, json
TOKEN = os.environ.get("TOKEN")
bot = telebot.TeleBot(TOKEN)

def load():
    try:
        with open("users.json","r") as f: return json.load(f)
    except: return {}
def save(d):
    with open("users.json","w") as f: json.dump(d,f)

@bot.message_handler(commands=['start'])
def start(m):
    users=load()
    uid=str(m.from_user.id)
    if uid not in users:
        users[uid]={"coins":0,"energy":100,"name":m.from_user.first_name}
        save(users)
    bot.send_message(m.chat.id, f"Салом {m.from_user.first_name}! 🪙\nБаланс: {users[uid]['coins']} | ⚡: {users[uid]['energy']}\n\nМонет босиш учун /tap ёз")

@bot.message_handler(commands=['tap'])
def tap(m):
    users=load(); uid=str(m.from_user.id)
    if users[uid]["energy"]>0:
        users[uid]["coins"]+=1; users[uid]["energy"]-=1; save(users)
        bot.send_message(m.chat.id, f"+1 🪙! Баланс: {users[uid]['coins']} | ⚡: {users[uid]['energy']}")
    else:
        bot.send_message(m.chat.id, "⚡ Энергия тугади! Эртага кут.")

bot.polling()
