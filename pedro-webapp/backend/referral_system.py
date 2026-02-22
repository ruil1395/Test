"""
Модуль реферальной системы
Генерация реферальных ссылок, отслеживание приглашений, начисление наград
"""
import hashlib
from typing import Optional, Tuple
from datetime import datetime


class ReferralSystem:
    """Класс для управления реферальной системой"""
    
    def __init__(self, base_url: str = "https://t.me/your_bot"):
        self.base_url = base_url
        self.referral_rewards = {
            'invite': 100,  # Награда за приглашение
            'active_invite': 50,  # Дополнительная награда когда приглашённый выполняет задание
        }
    
    def generate_referral_code(self, user_id: int, username: str = None) -> str:
        """
        Сгенерировать реферальный код для пользователя
        
        Args:
            user_id: Telegram ID пользователя
            username: Username пользователя (опционально)
        
        Returns:
            Уникальный реферальный код
        """
        # Создаём уникальную строку
        unique_string = f"{user_id}_{username or ''}_{datetime.now().isoformat()}"
        # Хэшируем
        hash_object = hashlib.md5(unique_string.encode())
        return hash_object.hexdigest()[:10].upper()
    
    def generate_referral_link(self, user_id: int, username: str = None, referral_code: str = None) -> str:
        """
        Сгенерировать реферальную ссылку
        
        Args:
            user_id: Telegram ID пользователя
            username: Username пользователя
            referral_code: Готовый реферальный код (если нет - сгенерируем)
        
        Returns:
            Полная реферальная ссылка
        """
        if not referral_code:
            referral_code = self.generate_referral_code(user_id, username)
        
        # Ссылка на бота с параметром start
        return f"{self.base_url}?start={referral_code}"
    
    def parse_referral_code(self, start_param: str) -> Optional[str]:
        """
        Извлечь реферальный код из параметра start
        
        Args:
            start_param: Параметр start из Telegram (после /start)
        
        Returns:
            Реферальный код или None
        """
        if not start_param or len(start_param) < 5:
            return None
        
        # Проверяем что это похож на реферальный код (10 символов, буквы и цифры)
        if start_param.isalnum() and len(start_param) <= 15:
            return start_param.upper()
        
        return None
    
    def validate_referral(self, referrer_id: int, referred_id: int) -> Tuple[bool, str]:
        """
        Проверить валидность приглашения
        
        Args:
            referrer_id: ID пригласившего
            referred_id: ID приглашённого
        
        Returns:
            (valid, message) - валидно ли и сообщение
        """
        if referrer_id == referred_id:
            return False, "Нельзя пригласить самого себя"
        
        # Здесь можно добавить дополнительные проверки
        # Например, проверка что пользователь ещё не был приглашён
        
        return True, "Приглашение валидно"
    
    def get_reward_for_action(self, action: str) -> int:
        """
        Получить размер награды за действие
        
        Args:
            action: Тип действия ('invite', 'active_invite')
        
        Returns:
            Размер награды в PEDRO
        """
        return self.referral_rewards.get(action, 0)


# Пример использования
if __name__ == "__main__":
    referral = ReferralSystem(base_url="https://t.me/pedro_rewards_bot")
    
    # Генерация реферальной ссылки
    link = referral.generate_referral_link(441292958, "admin")
    print(f"Реферальная ссылка: {link}")
    
    # Парсинг кода
    code = referral.parse_referral_code("ABC123XYZ")
    print(f"Реферальный код: {code}")
    
    print("✅ ReferralSystem готов к использованию")
