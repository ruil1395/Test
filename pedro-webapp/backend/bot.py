from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import WebAppInfo, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import asyncio
import os
import requests
from dotenv import load_dotenv

load_dotenv()

bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher()

API_URL = os.getenv("WEB_APP_URL", "http://localhost:5173").replace("trycloudflare.com", "localhost:5174").split("?")[0]

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start (с поддержкой рефералов)"""
    # Проверяем есть ли реферальный код в параметрах
    args = message.text.split() if message.text else []
    referral_code = args[1] if len(args) > 1 else None
    
    # Клавиатура с Web App
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎮 Открыть приложение", web_app=WebAppInfo(url=API_URL))]
        ],
        resize_keyboard=True
    )
    
    user_id = message.from_user.id
    username = message.from_user.username
    
    if referral_code:
        # Пользователь пришёл по реферальной ссылке
        try:
            # Активируем реферала через API
            response = requests.post(
                f"http://localhost:8000/api/referral/activate",
                json={"referred_id": user_id, "referral_code": referral_code},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                await message.answer(
                    f"🎉 Привет, {message.from_user.first_name}!\n\n"
                    f"Вы были приглашены в PEDRO Token Rewards!\n"
                    f"🎁 Ваш друг получит бонус за приглашение.\n\n"
                    "🪙 Выполняй задания и получай токены PEDRO\n"
                    "💰 Выводи токены на свой TON кошелек\n\n"
                    "Нажми на кнопку ниже, чтобы начать:",
                    reply_markup=keyboard
                )
                return
        except Exception as e:
            print(f"Ошибка активации реферала: {e}")
    
    # Обычное приветствие
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Добро пожаловать в PEDRO Token Rewards!\n\n"
        "🪙 Выполняй задания и получай токены PEDRO\n"
        "💰 Выводи токены на свой TON кошелек\n"
        "👥 Приглашай друзей и получай бонусы!\n\n"
        "Нажми на кнопку ниже, чтобы начать:",
        reply_markup=keyboard
    )


@dp.message(Command("referral"))
async def cmd_referral(message: types.Message):
    """Показать реферальную ссылку пользователя"""
    user_id = message.from_user.id
    username = message.from_user.username
    
    try:
        # Получить реферальную информацию из API
        response = requests.get(
            f"http://localhost:8000/api/referral/{user_id}",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Создаём инлайн-клавиатуру с кнопкой копирования
            inline_keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="📋 Копировать ссылку", callback_data=f"copy_referral_{data['referral_link']}")]
                ]
            )
            
            await message.answer(
                f"👥 Ваша реферальная ссылка:\n\n"
                f"<code>{data['referral_link']}</code>\n\n"
                f"📊 Статистика:\n"
                f"├─ Приглашено: {data['total_referrals']}\n"
                f"└─ Заработано: {data['earned']} PEDRO\n\n"
                f"Отправьте ссылку друзьям и получайте {100} PEDRO за каждого!",
                reply_markup=inline_keyboard,
                parse_mode="HTML"
            )
        else:
            await message.answer("❌ Ошибка получения реферальной ссылки")
            
    except Exception as e:
        print(f"Ошибка: {e}")
        await message.answer("❌ Ошибка получения данных")


@dp.message(Command("balance"))
async def cmd_balance(message: types.Message):
    """Показать баланс пользователя"""
    user_id = message.from_user.id
    
    try:
        response = requests.get(f"http://localhost:8000/api/user/{user_id}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            await message.answer(
                f"💰 Ваш баланс: <b>{data['balance']} PEDRO</b>\n\n"
                f"📊 Статистика:\n"
                f"├─ Заданий выполнено: (в разработке)\n"
                f"└─ Выведено: 0 PEDRO",
                parse_mode="HTML"
            )
        else:
            await message.answer("❌ Ошибка получения баланса")
    except Exception as e:
        await message.answer("❌ Ошибка подключения к серверу")


@dp.message(Command("wallet"))
async def cmd_wallet(message: types.Message):
    """Показать/изменить кошелек"""
    await message.answer(
        "👛 Привяжите TON кошелек для вывода токенов\n\n"
        "Сделайте это в нашем Web App приложении!"
    )


@dp.callback_query(lambda c: c.data.startswith("copy_referral_"))
async def process_referral_copy(callback_query: types.CallbackQuery):
    """Обработчик нажатия на кнопку копирования реферальной ссылки"""
    referral_link = callback_query.data.replace("copy_referral_", "")
    
    await callback_query.answer(
        f"Ссылка скопирована: {referral_link}",
        show_alert=True
    )


async def main():
    print("🤖 Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
