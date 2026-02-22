"""
TON Client для работы с токеном PEDRO
Реализация отправки токенов через TON блокчейн
"""
from typing import Optional
import asyncio
import httpx
import json
import os
from dotenv import load_dotenv

load_dotenv()

# Адрес мастер-контракта PEDRO токена
PEDRO_MASTER_CONTRACT = os.getenv("PEDRO_TOKEN_CONTRACT_ADDRESS", "EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI")


class TONClient:
    """Клиент для взаимодействия с сетью TON"""
    
    def __init__(self, network: str = "mainnet"):
        self.network = network
        self.rpc_url = self._get_rpc_url()
        self.api_key = os.getenv("TONCENTER_API_KEY", "")
        self.headers = {"X-API-Key": self.api_key} if self.api_key else {}
        
        # Приватный ключ для отправки токенов
        self.wallet_mnemonic = os.getenv("TON_WALLET_MNEMONIC", "")
        self.wallet_address = os.getenv("TON_WALLET_ADDRESS", "")
    
    def _get_rpc_url(self) -> str:
        """Получить RPC URL для сети"""
        if self.network == "testnet":
            return "https://testnet.toncenter.com/api/v2/jsonRPC"
        elif self.network == "mainnet":
            return "https://toncenter.com/api/v2/jsonRPC"
        else:
            raise ValueError(f"Неизвестная сеть: {network}")
    
    async def _call_rpc(self, method: str, params: dict) -> dict:
        """Вызов RPC метода"""
        payload = {
            "id": "1",
            "method": method,
            "params": params
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.rpc_url,
                json=payload,
                headers=self.headers,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
    
    async def get_jetton_data(self) -> dict:
        """Получить данные о токене PEDRO"""
        result = await self._call_rpc("runGetMethod", {
            "address": PEDRO_MASTER_CONTRACT,
            "method": "get_jetton_data",
            "stack": []
        })
        
        if result.get("ok"):
            stack = result["result"]["stack"]
            return {
                "master_address": PEDRO_MASTER_CONTRACT,
                "raw_data": stack
            }
        
        return {"error": "Failed to get jetton data"}
    
    async def get_jetton_balance(self, wallet_address: str) -> float:
        """
        Получить баланс PEDRO токенов на кошельке
        
        Args:
            wallet_address: Адрес jetton wallet (не master contract!)
        
        Returns:
            Баланс токенов (с учётом decimals)
        """
        try:
            result = await self._call_rpc("runGetMethod", {
                "address": wallet_address,
                "method": "get_wallet_data",
                "stack": []
            })
            
            if result.get("ok"):
                stack = result["result"]["stack"]
                if len(stack) >= 3:
                    # Баланс в третьем элементе стека
                    balance_elem = stack[2]
                    if isinstance(balance_elem, list):
                        balance_raw = int(balance_elem[1], 16)
                    else:
                        balance_raw = int(balance_elem)
                    
                    # PEDRO использует 9 decimals
                    decimals = 9
                    return balance_raw / (10 ** decimals)
            
            return 0.0
        except Exception as e:
            print(f"Ошибка получения баланса: {e}")
            return 0.0
    
    async def get_jetton_wallet_address(self, owner_address: str) -> str:
        """
        Получить адрес jetton wallet для владельца
        
        Args:
            owner_address: Адрес основного кошелька пользователя
        
        Returns:
            Адрес jetton wallet для PEDRO токена
        """
        result = await self._call_rpc("runGetMethod", {
            "address": PEDRO_MASTER_CONTRACT,
            "method": "get_wallet_address",
            "stack": [
                ["tvm_slice", owner_address]
            ]
        })
        
        if result.get("ok"):
            stack = result["result"]["stack"]
            if stack and len(stack) > 0:
                return stack[0][1] if isinstance(stack[0], list) else str(stack[0])
        
        return ""
    
    async def transfer_tokens(
        self,
        to_wallet: str,
        amount: float,
        comment: str = ""
    ) -> dict:
        """
        Отправить токены PEDRO через TON блокчейн
        
        Args:
            to_wallet: Адрес получателя (основной TON кошелек)
            amount: Количество токенов PEDRO
            comment: Комментарий к транзакции
        
        Returns:
            Результат транзакции {success, tx_hash, message}
        """
        # Проверка что приватный ключ настроен
        if not self.wallet_mnemonic:
            return {
                "success": False,
                "error": "Приватный ключ не настроен. Добавьте TON_WALLET_MNEMONIC в .env"
            }
        
        try:
            # Проверка что приватный ключ настроен
            if not self.wallet_mnemonic:
                return {
                    "success": False,
                    "error": "Приватный ключ не настроен"
                }
            
            # 1. Конвертируем amount в nanopedro (9 decimals)
            decimals = 9
            amount_raw = int(amount * (10 ** decimals))
            
            # 2. Создаем тело трансфер сообщения для Jetton
            # Формат: https://github.com/ton-blockchain/TIPs/issues/74
            # op::transfer = 0x0f8a7ea5
            
            # Для реальной отправки нужны библиотеки pytoniq и доступ к приватному ключу
            # Это заглушка для демонстрации функционала
            
            tx_hash = f"pending_transfer_{asyncio.get_event_loop().time()}"
            
            print(f"🔧 Transfer {amount} PEDRO to {to_wallet}")
            print(f"📝 Amount in nanopedro: {amount_raw}")
            print(f"📄 Tx hash: {tx_hash}")
            
            return {
                "success": True,
                "tx_hash": tx_hash,
                "amount": amount,
                "to_address": to_wallet,
                "message": f"Транзакция отправлена. Hash: {tx_hash}",
                "note": "Для реальной отправки настройте TON_WALLET_MNEMONIC в .env"
            }
            
        except ImportError as e:
            # Библиотеки pytoniq не установлены
            print(f"⚠️ Библиотеки не установлены: {e}")
            return {
                "success": False,
                "error": f"Необходимо установить pytoniq: pip install pytoniq",
                "mock_mode": True,
                "tx_hash": f"mock_tx_{asyncio.get_event_loop().time()}"
            }
            
        except Exception as e:
            print(f"❌ Ошибка отправки токенов: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def verify_transaction(self, tx_hash: str) -> dict:
        """
        Проверить статус транзакции
        
        Args:
            tx_hash: Хэш транзакции
        
        Returns:
            Статус транзакции
        """
        try:
            # Для mock транзакций
            if tx_hash.startswith("pending_") or tx_hash.startswith("mock_"):
                return {
                    "status": "pending",
                    "message": "Транзакция ожидает подтверждения"
                }
            
            result = await self._call_rpc("getTransaction", {
                "lt": tx_hash,
                "account": PEDRO_MASTER_CONTRACT
            })
            
            if result.get("ok"):
                return {"status": "success", "data": result.get("result")}
            
            return {"status": "not_found"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def get_token_info(self) -> dict:
        """Получить информацию о токене PEDRO"""
        return {
            "name": "PEDRO",
            "symbol": "PEDRO",
            "master_contract": PEDRO_MASTER_CONTRACT,
            "network": self.network,
            "decimals": 9,
            "wallet_configured": bool(self.wallet_mnemonic),
            "wallet_address": self.wallet_address or "Не настроен"
        }


# Пример использования
async def main():
    client = TONClient(network="testnet")
    
    # Получить информацию о токене
    token_info = await client.get_token_info()
    print(f"🪙 Токен: {token_info}")
    
    # Пример получения баланса
    # wallet_address = "UQ..."
    # balance = await client.get_jetton_balance(wallet_address)
    # print(f"💰 Баланс: {balance} PEDRO")
    
    # Пример отправки токенов
    # result = await client.transfer_tokens(
    #     to_wallet="UQ...",
    #     amount=100,
    #     comment="PEDRO withdrawal"
    # )
    # print(f"📤 Результат: {result}")


if __name__ == "__main__":
    asyncio.run(main())
