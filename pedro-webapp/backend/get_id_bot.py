"""
Скрипт для получения Telegram ID через бота
Запустите и отправьте боту любое сообщение
"""
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher()

@dp.message(Command("id"))
async def cmd_id(message: types.Message):
    """Показать Telegram ID пользователя"""
    await message.answer(
        f"🆔 Ваш Telegram ID: <code>{message.from_user.id}</code>\n\n"
        f"👤 Имя: {message.from_user.first_name}\n"
        f"📝 Username: @{message.from_user.username or 'нет'}"
    )

@dp.message()
async def echo_id(message: types.Message):
    """Показывать ID на любое сообщение"""
    await message.answer(
        f"🆔 Ваш Telegram ID: <code>{message.from_user.id}</code>\n\n"
        f"ℹ️ Отправьте /id чтобы получить информацию"
    )

async def main():
    print(f"🤖 Бот запущен. Отправьте любое сообщение для получения ID.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
