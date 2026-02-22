"""
Модуль для верификации заданий
Проверка подписок, приглашений и других действий
"""
import requests
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


class TaskVerifier:
    """Класс для верификации выполнения заданий"""
    
    def __init__(self, bot_token: str = None):
        self.bot_token = bot_token or BOT_TOKEN
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def check_channel_subscription(self, user_id: int, channel_username: str) -> bool:
        """
        Проверить подписку пользователя на канал
        
        Args:
            user_id: Telegram ID пользователя
            channel_username: Username канала (без @)
        
        Returns:
            True если подписан
        """
        try:
            # Добавляем @ если нет
            if not channel_username.startswith('@'):
                channel_username = '@' + channel_username
            
            url = f"{self.api_url}/getChatMember"
            params = {
                "chat_id": channel_username,
                "user_id": user_id
            }
            
            response = requests.get(url, params=params, timeout=10)
            result = response.json()
            
            if not result.get("ok"):
                return False
            
            status = result["result"]["status"]
            
            # Проверка статуса
            return status in ["member", "administrator", "creator"]
            
        except Exception as e:
            print(f"Ошибка проверки подписки: {e}")
            return False
    
    def check_chat_membership(self, user_id: int, chat_username: str) -> bool:
        """
        Проверить членство пользователя в чате
        
        Args:
            user_id: Telegram ID пользователя
            chat_username: Username чата (без @)
        
        Returns:
            True если является участником
        """
        return self.check_channel_subscription(user_id, chat_username)
    
    def get_user_profile_photos(self, user_id: int) -> Optional[dict]:
        """
        Получить фото профиля пользователя (проверка что пользователь существует)
        
        Args:
            user_id: Telegram ID пользователя
        
        Returns:
            Информация о фото или None
        """
        try:
            url = f"{self.api_url}/getUserProfilePhotos"
            params = {"user_id": user_id}
            
            response = requests.get(url, params=params, timeout=10)
            return response.json()
            
        except Exception as e:
            print(f"Ошибка получения профиля: {e}")
            return None
    
    def verify_invite(self, user_id: int, referrer_id: int) -> bool:
        """
        Проверить что пользователь был приглашён
        
        Args:
            user_id: ID приглашённого пользователя
            referrer_id: ID пригласившего
        
        Returns:
            True если приглашение валидно
        """
        # Простая проверка - существует ли приглашённый пользователь
        profile = self.get_user_profile_photos(user_id)
        return profile is not None and profile.get("ok", False)
    
    def send_notification(self, user_id: int, message: str):
        """
        Отправить уведомление пользователю
        
        Args:
            user_id: Telegram ID пользователя
            message: Текст сообщения
        """
        try:
            url = f"{self.api_url}/sendMessage"
            params = {
                "chat_id": user_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            requests.post(url, params=params, timeout=10)
            
        except Exception as e:
            print(f"Ошибка отправки уведомления: {e}")


# Пример использования
if __name__ == "__main__":
    verifier = TaskVerifier()
    
    # Тест проверки подписки
    # result = verifier.check_channel_subscription(441292958, "telegram")
    # print(f"Подписан: {result}")
    
    print("✅ TaskVerifier готов к использованию")
