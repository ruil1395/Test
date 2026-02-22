"""
Скрипт для создания тестовых заданий
"""
import asyncio
import aiohttp
import json


async def create_task(session, task_data):
    """Создать задание через API"""
    url = "http://localhost:8000/api/admin/task"
    
    async with session.post(url, json=task_data) as response:
        if response.status == 200:
            result = await response.json()
            print(f"✓ Задание создано: {result['title']}")
            return result
        else:
            print(f"✗ Ошибка: {await response.text()}")
            return None


async def main():
    """Создать тестовые задания"""
    
    tasks = [
        {
            "title": "Подпишись на наш канал",
            "description": "Подпишитесь на официальный канал PEDRO Token в Telegram",
            "reward": 100,
            "task_type": "subscribe",
            "required_data": json.dumps({"channel": "@pedro_token"})
        },
        {
            "title": "Пригласи друга",
            "description": "Пригласите друга в проект по вашей реферальной ссылке",
            "reward": 250,
            "task_type": "invite",
            "required_data": None
        },
        {
            "title": "Посмотри видео",
            "description": "Посмотрите видео о проекте PEDRO Token на YouTube",
            "reward": 50,
            "task_type": "view",
            "required_data": json.dumps({"url": "https://youtube.com/..."})
        },
        {
            "title": "Вступи в чат",
            "description": "Вступите в официальный чат сообщества PEDRO",
            "reward": 75,
            "task_type": "subscribe",
            "required_data": json.dumps({"chat": "@pedro_chat"})
        },
        {
            "title": "Сделай репост",
            "description": "Сделайте репост записи о PEDRO Token",
            "reward": 150,
            "task_type": "share",
            "required_data": json.dumps({"post_url": "https://t.me/..."})
        }
    ]
    
    async with aiohttp.ClientSession() as session:
        print("🚀 Создаём тестовые задания...\n")
        
        for task in tasks:
            await create_task(session, task)
            await asyncio.sleep(0.5)  # Небольшая задержка между запросами
        
        print("\n✅ Готово!")


if __name__ == "__main__":
    asyncio.run(main())
