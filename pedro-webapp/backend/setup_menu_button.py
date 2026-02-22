"""
Скрипт для настройки Menu Button в Telegram боте
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEB_APP_URL = os.getenv("WEB_APP_URL")

# Настройка Menu Button через Telegram API
url = f"https://api.telegram.org/bot{BOT_TOKEN}/setChatMenuButton"

data = {
    "menu_button": {
        "type": "web_app",
        "text": "🎮 PEDRO Rewards",
        "web_app": {
            "url": WEB_APP_URL
        }
    }
}

response = requests.post(url, json=data)

if response.status_code == 200:
    print("✅ Menu Button настроен успешно!")
    print(f"📱 Кнопка: 🎮 PEDRO Rewards")
    print(f"🔗 URL: {WEB_APP_URL}")
    print("\nТеперь откройте бота в Telegram и нажмите на кнопку!")
else:
    print(f"❌ Ошибка: {response.json()}")
