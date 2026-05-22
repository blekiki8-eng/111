import sqlite3
import json
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)

TOKEN = "ТВІЙ_ТОКЕН_БОТА"  # З @BotFather
bot = Bot(token=TOKEN)
dp = Dispatcher()

def init_db():
    conn = sqlite3.connect("crypto_empire.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tycoons (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            net_worth REAL DEFAULT 0.0,
            passive_rate REAL DEFAULT 0.0
        )
    """)
    conn.commit()
    conn.close()

init_db()

@dp.message(Command("start"))
async def start_game(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    conn = sqlite3.connect("crypto_empire.db")
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO tycoons (user_id, username) VALUES (?, ?)", (user_id, username))
    conn.commit()
    conn.close()

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 ЗАПУСТИТИ БІЗНЕС-ІМПЕРІЮ", web_app=types.WebAppInfo(url="ТВІЙ_URL_НА_VERCEL"))],
        [InlineKeyboardButton(text="🏆 Глобальний ТОП Магнатів", callback_data="leaderboard")]
    ])

    await message.answer(
        f"👔 **Вітаємо у Crypto Tycoon, {username}!**\n\n"
        f"Ти починаєш звичайним розробником без цента в кишені. Твоя мета — побудувати найбільшу крипто-імперію у світі, скупити всі дата-центри, обіграти криптобіржу та очолити світовий рейтинг!\n\n"
        f"Клікай, купуй пасивні бізнеси та піднімайся на вершину:", reply_markup=kb
    )

# СИНХРОНІЗАЦІЯ ХМАРНОГО ЗБЕРЕЖЕННЯ З WEB APP
@dp.message(F.web_app_data)
async def sync_save(message: types.Message):
    data = json.loads(message.web_app_data.data)
    money = float(data.get("money", 0))
    income = float(data.get("income", 0))
    user_id = message.from_user.id
    
    conn = sqlite3.connect("crypto_empire.db")
    cursor = conn.cursor()
    
    # Записуємо прогрес
    cursor.execute("UPDATE tycoons SET net_worth = ?, passive_rate = ? WHERE user_id = ?", (money, income, user_id))
    conn.commit()
    conn.close()
    
    await message.answer(f"💾 **Прогрес успішно збережено в хмару!**\nКапітал: `{money:.2f} $`\nШвидкість фарму: `{income:.2f} $/сек`")

# СВІТОВА ТАБЛИЦЯ ЛІДЕРІВ
@dp.callback_query(F.data == "leaderboard")
async def show_leaders(callback: types.CallbackQuery):
    conn = sqlite3.connect("crypto_empire.db")
    cursor = conn.cursor()
    cursor.execute("SELECT username, net_worth, passive_rate FROM tycoons ORDER BY net_worth DESC LIMIT 10")
    leaders = cursor.fetchall()
    conn.close()
    
    text = "🏆 **СВІТОВИЙ РЕЙТИНГ КРИПТО-МАГНАТІВ:**\n\n"
    for idx, tycoon in enumerate(leaders, 1):
        text += f"{idx}. 👑 {tycoon[0]} — `{tycoon[1]:.2f} $` (+{tycoon[2]:.1f}/с)\n"
        
    await callback.message.answer(text)
    await callback.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())