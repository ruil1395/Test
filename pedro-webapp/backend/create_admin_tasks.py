"""
Скрипт для создания заданий через API
"""
import requests
import json

API_URL = "http://localhost:8000/api"

# Примеры заданий
tasks = [
    {
        "title": "Подписаться на YouTube канал",
        "description": "Подпишитесь на наш YouTube канал о PEDRO Token",
        "reward": 200,
        "task_type": "subscribe",
        "required_data": json.dumps({"url": "https://youtube.com/@pedro_token"})
    },
    {
        "title": "Поставить лайк посту",
        "description": "Поставьте лайк на закреплённый пост в Telegram",
        "reward": 50,
        "task_type": "like",
        "required_data": json.dumps({"post_url": "https://t.me/pedro_token/1"})
    },
    {
        "title": "Рассказать друзьям",
        "description": "Отправьте ссылку на проект 3 друзьям",
        "reward": 300,
        "task_type": "share",
        "required_data": None
    }
]

print("📝 Создание новых заданий...\n")

for task in tasks:
    response = requests.post(f"{API_URL}/admin/task", json=task)
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Создано: {result['title']} - {result['reward']} PEDRO")
    else:
        print(f"❌ Ошибка: {response.text}")

print("\n✅ Готово!")
