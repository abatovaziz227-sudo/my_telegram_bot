import telebot
from telebot import types
import sqlite3

TOKEN = "8385897495:AAEK7-TeFwG6ftutUODmtQQgA3McWqBCJAM"
bot = telebot.TeleBot(TOKEN)

ADMIN_ID = 957915860  # o'zingni ID

# 🧠 DATABASE
conn = sqlite3.connect("videos.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS videos (
    num INTEGER PRIMARY KEY,
    file_id TEXT
)
""")
conn.commit()

user_state = {}

# 🔰 START
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup(row_width=2)

    markup.add(
        types.InlineKeyboardButton("📚 1-Rus tili", callback_data="cat_1"),
        types.InlineKeyboardButton("📚 2-Rus tili", callback_data="cat_2"),
        types.InlineKeyboardButton("📚 3-Rus tili", callback_data="cat_3"),
        types.InlineKeyboardButton("📚 4-Rus tili", callback_data="cat_4"),
    )

    markup.add(types.InlineKeyboardButton("🔍 Qidiruv", callback_data="search"))

    if message.chat.id == ADMIN_ID:
        markup.add(types.InlineKeyboardButton("👑 Admin Panel", callback_data="admin"))

    bot.send_message(message.chat.id, "Bo‘limni tanlang:", reply_markup=markup)


# 📂 KATEGORIYA (faqat raqamlar)
@bot.callback_query_handler(func=lambda call: call.data.startswith("cat_"))
def category(call):
    cat = int(call.data.split("_")[1])

    markup = types.InlineKeyboardMarkup(row_width=4)

    start_num = (cat - 1) * 27 + 1
    end_num = start_num + 27

    for i in range(start_num, end_num):
        markup.add(types.InlineKeyboardButton(str(i), callback_data=f"vid_{i}"))

    markup.add(types.InlineKeyboardButton("🔙 Orqaga", callback_data="back_main"))

    bot.edit_message_text("Videoni tanlang:", call.message.chat.id, call.message.message_id, reply_markup=markup)


# 🎬 VIDEO YUBORISH (BAZADAN)
@bot.callback_query_handler(func=lambda call: call.data.startswith("vid_"))
def send_video(call):
    num = int(call.data.split("_")[1])

    cursor.execute("SELECT file_id FROM videos WHERE num=?", (num,))
    result = cursor.fetchone()

    if result:
        bot.send_video(call.message.chat.id, result[0], caption=f"📹 Dars {num}")
    else:
        bot.send_message(call.message.chat.id, "❌ Video topilmadi")


# 🔙 ORQAGA
@bot.callback_query_handler(func=lambda call: call.data == "back_main")
def back_main(call):
    start(call.message)


# 🔍 QIDIRUV
@bot.callback_query_handler(func=lambda call: call.data == "search")
def search_btn(call):
    bot.send_message(call.message.chat.id, "Video raqamini yuboring (1-108):")


# 👑 ADMIN PANEL
@bot.callback_query_handler(func=lambda call: call.data == "admin")
def admin_panel(call):
    if call.message.chat.id != ADMIN_ID:
        return

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("➕ Video qo‘shish", callback_data="add_video"))

    bot.edit_message_text("👑 Admin panel", call.message.chat.id, call.message.message_id, reply_markup=markup)


# ➕ VIDEO QO‘SHISH
@bot.callback_query_handler(func=lambda call: call.data == "add_video")
def add_video(call):
    if call.message.chat.id != ADMIN_ID:
        return

    user_state[call.message.chat.id] = "waiting_video"
    bot.send_message(call.message.chat.id, "🎬 Video yuboring:")


# 🎥 VIDEO QABUL QILISH
@bot.message_handler(content_types=['video'])
def handle_video(message):
    if user_state.get(message.chat.id) == "waiting_video":
        file_id = message.video.file_id
        user_state[message.chat.id] = file_id
        bot.send_message(message.chat.id, "Endi video raqamini yuboring:")


# 🔢 SAQLASH + QIDIRUV
@bot.message_handler(func=lambda m: m.text and m.text.isdigit())
def handle_numbers(message):
    user_id = message.chat.id
    num = int(message.text)

    state = user_state.get(user_id)

    # 🟢 ADMIN VIDEO SAQLASH
    if state and isinstance(state, str):
        cursor.execute("INSERT OR REPLACE INTO videos (num, file_id) VALUES (?, ?)", (num, state))
        conn.commit()

        bot.send_message(user_id, f"✅ Video {num} saqlandi")
        user_state[user_id] = None
        return

    # 🔵 QIDIRUV
    cursor.execute("SELECT file_id FROM videos WHERE num=?", (num,))
    result = cursor.fetchone()

    if result:
        bot.send_video(user_id, result[0], caption=f"📹 Dars {num}")
    else:
        bot.send_message(user_id, "❌ Bunday video yo‘q")


print("Bot ishlayapti...")
bot.polling(none_stop=True)