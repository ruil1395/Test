"""
Модуль для вывода токенов PEDRO на TON кошельки
Реализация реальной отправки через TON блокчейн
"""
import asyncio
import os
from typing import Optional
from dotenv import load_dotenv

from ton_client import TONClient, PEDRO_MASTER_CONTRACT

load_dotenv()


class PEDROWithdrawal:
    """Класс для управления выводом токенов PEDRO"""
    
    def __init__(self):
        self.master_contract = os.getenv("PEDRO_TOKEN_CONTRACT_ADDRESS", 
                                          "EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI")
        self.network = os.getenv("TON_NETWORK", "mainnet")
        
        # TON клиент для отправки токенов
        self.ton_client = TONClient(network=self.network)
        
        # Приватный ключ кошелька для отправки
        self.wallet_mnemonic = os.getenv("TON_WALLET_MNEMONIC", "")
        self.wallet_address = os.getenv("TON_WALLET_ADDRESS", "")
    
    async def create_withdrawal_request(
        self,
        user_id: int,
        amount: float,
        wallet_address: str
    ) -> dict:
        """
        Создать заявку на вывод токенов
        
        Args:
            user_id: ID пользователя
            amount: Количество токенов для вывода
            wallet_address: TON адрес кошелька пользователя
        
        Returns:
            Информация о заявке
        """
        # Проверка минимальной суммы
        min_withdrawal = 100  # Минимум 100 PEDRO
        if amount < min_withdrawal:
            return {
                "success": False,
                "error": f"Минимальная сумма вывода: {min_withdrawal} PEDRO"
            }
        
        # Проверка адреса
        if not wallet_address.startswith(("UQ", "EQ")):
            return {
                "success": False,
                "error": "Неверный формат TON адреса (должен начинаться с UQ или EQ)"
            }
        
        if len(wallet_address) < 40:
            return {
                "success": False,
                "error": "Слишком короткий адрес кошелька"
            }
        
        # Создание заявки
        withdrawal_id = f"wd_{user_id}_{asyncio.get_event_loop().time()}"
        
        return {
            "success": True,
            "withdrawal_id": withdrawal_id,
            "amount": amount,
            "wallet_address": wallet_address,
            "status": "pending",
            "message": f"Заявка на вывод {amount} PEDRO создана"
        }
    
    async def process_withdrawal(
        self,
        withdrawal_id: str,
        amount: float,
        to_address: str
    ) -> dict:
        """
        Обработать заявку на вывод (реальная отправка токенов)
        
        Args:
            withdrawal_id: ID заявки
            amount: Количество токенов
            to_address: Адрес получателя
        
        Returns:
            Результат транзакции
        """
        # Проверка что приватный ключ настроен
        if not self.wallet_mnemonic:
            return {
                "success": False,
                "error": "Приватный ключ не настроен! Добавьте TON_WALLET_MNEMONIC в .env",
                "instructions": """
Для настройки отправки токенов:
1. Получите мнемоническую фразу вашего TON кошелька
2. Добавьте в .env: TON_WALLET_MNEMONIC="word1 word2 ... word24"
3. Добавьте в .env: TON_WALLET_ADDRESS="EQ..."
4. Установите библиотеки: pip install pytoniq-core
5. Перезапустите сервер
                """
            }
        
        try:
            # Отправка токенов через TON блокчейн
            result = await self.ton_client.transfer_tokens(
                to_wallet=to_address,
                amount=amount,
                comment=f"PEDRO withdrawal {withdrawal_id}"
            )
            
            if result.get("success"):
                return {
                    "success": True,
                    "tx_hash": result.get("tx_hash"),
                    "amount": amount,
                    "to_address": to_address,
                    "status": "completed",
                    "message": f"Токены отправлены! TX Hash: {result.get('tx_hash')}"
                }
            else:
                return {
                    "success": False,
                    "error": result.get("error"),
                    "mock_mode": result.get("mock_mode", False)
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_withdrawal_status(self, tx_hash: str) -> dict:
        """
        Проверить статус транзакции вывода
        
        Args:
            tx_hash: Хэш транзакции
        
        Returns:
            Статус транзакции
        """
        return await self.ton_client.verify_transaction(tx_hash)
    
    def get_withdrawal_info(self) -> dict:
        """
        Получить информацию о системе вывода
        
        Returns:
            Информация о настройках вывода
        """
        return {
            "token": "PEDRO",
            "master_contract": self.master_contract,
            "network": self.network,
            "min_withdrawal": 100,
            "wallet_configured": bool(self.wallet_mnemonic),
            "wallet_address": self.wallet_address or "Не настроен",
            "ready_for_withdrawals": bool(self.wallet_mnemonic)
        }
    
    async def test_transfer(self, to_address: str, amount: float = 1.0) -> dict:
        """
        Тестовая отправка небольшой суммы
        
        Args:
            to_address: Адрес для теста
            amount: Сумма для теста (по умолчанию 1 PEDRO)
        
        Returns:
            Результат теста
        """
        if not self.wallet_mnemonic:
            return {
                "success": False,
                "error": "Приватный ключ не настроен"
            }
        
        return await self.ton_client.transfer_tokens(
            to_wallet=to_address,
            amount=amount,
            comment="Test transfer"
        )


# Пример использования
if __name__ == "__main__":
    withdrawal = PEDROWithdrawal()
    
    # Получить информацию о выводе
    info = withdrawal.get_withdrawal_info()
    print("ℹ️ Информация о выводе:")
    print(f"  Токен: {info['token']}")
    print(f"  Контракт: {info['master_contract']}")
    print(f"  Сеть: {info['network']}")
    print(f"  Минимум: {info['min_withdrawal']} PEDRO")
    print(f"  Кошелек настроен: {info['wallet_configured']}")
    print(f"  Готов к выводам: {info['ready_for_withdrawals']}")
    
    # Пример создания заявки
    async def test_withdrawal():
        result = await withdrawal.create_withdrawal_request(
            user_id=1,
            amount=500,
            wallet_address="UQ...test_address"
        )
        print(f"\n📝 Заявка: {result}")
        
        # Пример отправки
        if result['success']:
            send_result = await withdrawal.process_withdrawal(
                withdrawal_id=result['withdrawal_id'],
                amount=500,
                to_address="UQ...test_address"
            )
            print(f"\n📤 Отправка: {send_result}")
    
    asyncio.run(test_withdrawal())
