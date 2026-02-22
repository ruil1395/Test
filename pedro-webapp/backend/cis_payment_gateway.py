"""
Платежный шлюз для СНГ региона
Поддержка: CryptoBot, AAIO, Cryptomus, Payok, YooKassa
"""
import asyncio
import httpx
import os
import hashlib
import hmac
import json
from typing import Optional, Dict
from dotenv import load_dotenv

load_dotenv()


class CISPaymentGateway:
    """Платежный шлюз для СНГ"""
    
    def __init__(self):
        # CryptoBot (Telegram Crypto Bot)
        self.cryptobot_token = os.getenv("CRYPTOBOT_TOKEN", "")
        
        # AAIO
        self.aaio_merchant_id = os.getenv("AAIO_MERCHANT_ID", "")
        self.aaio_key_1 = os.getenv("AAIO_KEY_1", "")
        self.aaio_key_2 = os.getenv("AAIO_KEY_2", "")
        
        # Cryptomus
        self.cryptomus_api_key = os.getenv("CRYPTOMUS_API_KEY", "")
        self.cryptomus_uuid = os.getenv("CRYPTOMUS_UUID", "")
        
        # Payok
        self.payok_api_id = os.getenv("PAYOK_API_ID", "")
        self.payok_key = os.getenv("PAYOK_KEY", "")
        
        # YooKassa (для РФ)
        self.yookassa_shop_id = os.getenv("YOOKASSA_SHOP_ID", "")
        self.yookassa_secret_key = os.getenv("YOOKASSA_SECRET_KEY", "")
        
        # TON кошелек для прямых переводов
        self.ton_wallet = os.getenv("TON_WALLET_ADDRESS", "")
    
    # ==================== CRYPTOBOT ====================
    
    async def create_cryptobot_invoice(
        self,
        amount: float,
        currency: str = "TON",
        description: str = "Donation"
    ) -> Dict:
        """
        Создать инвойс в CryptoBot
        
        Args:
            amount: Сумма в криптовалюте
            currency: Валюта (TON, USDT, BTC, ETH)
            description: Описание
        
        Returns:
            Данные инвойса
        """
        if not self.cryptobot_token:
            return {"success": False, "error": "CryptoBot token не настроен"}
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://pay.crypt.bot/api/createInvoice",
                    headers={
                        "Crypto-Bot-API-Token": self.cryptobot_token,
                        "Content-Type": "application/json"
                    },
                    json={
                        "amount": str(amount),
                        "asset": currency,
                        "description": description,
                        "payload": json.dumps({"type": "donation"})
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("ok"):
                        result = data["result"]
                        return {
                            "success": True,
                            "provider": "cryptobot",
                            "invoice_id": result["invoice_id"],
                            "invoice_url": result["invoice_url"],
                            "amount": result["amount"],
                            "currency": result["asset"]
                        }
                
                return {"success": False, "error": response.text}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== AAIO ====================
    
    def create_aaio_signature(self, data: dict) -> str:
        """Создать подпись для AAIO"""
        signature = f"{data['merchant_id']}{data['amount']}{data['secret']}{data['order_id']}"
        return hashlib.sha256(signature.encode()).hexdigest()
    
    async def create_aaio_payment(
        self,
        amount: float,
        order_id: str,
        currency: str = "RUB"
    ) -> Dict:
        """
        Создать платеж через AAIO
        
        Args:
            amount: Сумма
            order_id: ID заказа
            currency: Валюта (RUB, USD, KZT, UAH, GEL, CNY, TRY, EUR)
        
        Returns:
            Данные для оплаты
        """
        if not self.aaio_merchant_id:
            # Режим без API - заглушка
            return {
                "success": True,
                "provider": "aaio_manual",
                "amount": amount,
                "currency": currency,
                "instruction": f"Перейдите на aaio.so для оплаты заказа {order_id}"
            }
        
        try:
            data = {
                "merchant_id": self.aaio_merchant_id,
                "amount": str(amount),
                "currency": currency,
                "order_id": order_id,
                "sign": self.create_aaio_signature({
                    "merchant_id": self.aaio_merchant_id,
                    "amount": str(amount),
                    "secret": self.aaio_key_1,
                    "order_id": order_id
                })
            }
            
            # Формируем URL для оплаты
            payment_url = f"https://aaio.so/merchant/{data['sign']}"
            
            return {
                "success": True,
                "provider": "aaio",
                "payment_url": payment_url,
                "amount": amount,
                "currency": currency,
                "order_id": order_id
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== CRYPTOMUS ====================
    
    async def create_cryptomus_payment(
        self,
        amount_usd: float,
        order_id: str,
        currency: str = "USDT"
    ) -> Dict:
        """
        Создать платеж через Cryptomus
        
        Args:
            amount_usd: Сумма в USD
            order_id: ID заказа
            currency: Криптовалюта (USDT, TON, BTC, ETH)
        
        Returns:
            Данные платежа
        """
        if not self.cryptomus_api_key:
            return {
                "success": True,
                "provider": "cryptomus_manual",
                "amount": amount_usd,
                "instruction": "CryptoBot не настроен. Используйте прямой перевод."
            }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.cryptomus.com/v1/payment",
                    headers={
                        "merchant": self.cryptomus_uuid,
                        "sign": self.cryptomus_api_key,
                        "Content-Type": "application/json"
                    },
                    json={
                        "amount": str(amount_usd),
                        "currency": "USD",
                        "order_id": order_id,
                        "to_currency": currency
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("state") == 0:  # Успех
                        result = data["result"]
                        return {
                            "success": True,
                            "provider": "cryptomus",
                            "payment_id": result["uuid"],
                            "payment_url": result["url"],
                            "amount": result["amount"],
                            "currency": result["currency"],
                            "address": result["address"]  # Адрес для оплаты
                        }
                
                return {"success": False, "error": response.text}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== PAYOK ====================
    
    def create_payok_signature(self, data: dict) -> str:
        """Создать подпись для Payok"""
        signature = f"{data['api_id']}{data['amount']}{data['order_id']}{data['key']}"
        return hashlib.sha256(signature.encode()).hexdigest().upper()
    
    async def create_payok_payment(
        self,
        amount: float,
        order_id: str
    ) -> Dict:
        """
        Создать платеж через Payok
        
        Args:
            amount: Сумма в RUB
            order_id: ID заказа
        
        Returns:
            Данные платежа
        """
        if not self.payok_api_id:
            return {
                "success": True,
                "provider": "payok_manual",
                "amount": amount,
                "instruction": "Payok не настроен"
            }
        
        try:
            data = {
                "api_id": self.payok_api_id,
                "amount": str(amount),
                "order_id": order_id,
                "sign": self.create_payok_signature({
                    "api_id": self.payok_api_id,
                    "amount": str(amount),
                    "order_id": order_id,
                    "key": self.payok_key
                })
            }
            
            return {
                "success": True,
                "provider": "payok",
                "payment_url": f"https://payok.io/payment/{data['sign']}",
                "amount": amount,
                "order_id": order_id
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== YOOKASSA ====================
    
    async def create_yookassa_payment(
        self,
        amount: float,
        order_id: str,
        description: str = "Оплата заказа"
    ) -> Dict:
        """
        Создать платеж через YooKassa
        
        Args:
            amount: Сумма в RUB
            order_id: ID заказа
            description: Описание
        
        Returns:
            Данные платежа
        """
        if not self.yookassa_shop_id:
            return {
                "success": True,
                "provider": "yookassa_manual",
                "amount": amount,
                "instruction": "YooKassa не настроена"
            }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.yookassa.ru/v3/payments",
                    auth=(self.yookassa_shop_id, self.yookassa_secret_key),
                    headers={
                        "Content-Type": "application/json",
                        "Idempotence-Key": order_id
                    },
                    json={
                        "amount": {
                            "value": str(amount),
                            "currency": "RUB"
                        },
                        "confirmation": {
                            "type": "redirect",
                            "return_url": "https://your-bot.com/success"
                        },
                        "capture": True,
                        "description": description
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "provider": "yookassa",
                        "payment_id": data["id"],
                        "payment_url": data["confirmation"]["confirmation_url"],
                        "amount": amount
                    }
                
                return {"success": False, "error": response.text}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== ВЫБОР ПЛАТЕЖКИ ====================
    
    def get_available_providers(self) -> list:
        """Получить список доступных платежных систем"""
        providers = []
        
        if self.cryptobot_token:
            providers.append({
                "id": "cryptobot",
                "name": "CryptoBot",
                "type": "crypto",
                "currencies": ["TON", "USDT", "BTC", "ETH", "LTC", "BCH"],
                "commission": "1%",
                "icon": "🤖"
            })
        
        if self.aaio_merchant_id:
            providers.append({
                "id": "aaio",
                "name": "AAIO",
                "type": "fiat_crypto",
                "currencies": ["RUB", "USD", "EUR", "KZT", "UAH", "GEL", "CNY", "TRY"],
                "commission": "2-4%",
                "icon": "💳"
            })
        
        if self.cryptomus_api_key:
            providers.append({
                "id": "cryptomus",
                "name": "Cryptomus",
                "type": "crypto",
                "currencies": ["USDT", "TON", "BTC", "ETH", "LTC", "BCH", "TRX"],
                "commission": "0.4-2%",
                "icon": "🦎"
            })
        
        if self.payok_api_id:
            providers.append({
                "id": "payok",
                "name": "Payok",
                "type": "fiat",
                "currencies": ["RUB"],
                "commission": "2.5-4%",
                "icon": "💳"
            })
        
        if self.yookassa_shop_id:
            providers.append({
                "id": "yookassa",
                "name": "YooKassa",
                "type": "fiat",
                "currencies": ["RUB"],
                "commission": "1.9-2.8%",
                "icon": "💰"
            })
        
        # Всегда доступен прямой перевод TON
        providers.append({
            "id": "direct_ton",
            "name": "Прямой перевод TON",
            "type": "crypto",
            "currencies": ["TON"],
            "commission": "0%",
            "icon": "💎"
        })
        
        return providers
    
    async def create_payment(
        self,
        provider: str,
        amount: float,
        order_id: str,
        currency: str = "RUB"
    ) -> Dict:
        """
        Создать платеж через выбранного провайдера
        
        Args:
            provider: ID провайдера (cryptobot, aaio, cryptomus, payok, yookassa)
            amount: Сумма
            order_id: ID заказа
            currency: Валюта
        
        Returns:
            Результат создания платежа
        """
        if provider == "cryptobot":
            return await self.create_cryptobot_invoice(amount, currency, f"Order {order_id}")
        
        elif provider == "aaio":
            return await self.create_aaio_payment(amount, order_id, currency)
        
        elif provider == "cryptomus":
            return await self.create_cryptomus_payment(amount, order_id, currency)
        
        elif provider == "payok":
            return await self.create_payok_payment(amount, order_id)
        
        elif provider == "yookassa":
            return await self.create_yookassa_payment(amount, order_id)
        
        elif provider == "direct_ton":
            return {
                "success": True,
                "provider": "direct_ton",
                "amount": amount,
                "currency": "TON",
                "pay_address": self.ton_wallet or "EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI",
                "instruction": f"Отправьте {amount} TON на адрес {self.ton_wallet}"
            }
        
        return {"success": False, "error": "Неизвестный провайдер"}


# Пример использования
if __name__ == "__main__":
    gateway = CISPaymentGateway()
    
    # Получить доступные провайдеры
    providers = gateway.get_available_providers()
    print("💳 Доступные платежные системы:")
    for p in providers:
        print(f"  {p['icon']} {p['name']} - {p['commission']} ({', '.join(p['currencies'])})")
    
    # Пример создания платежа
    async def test_payment():
        # CryptoBot
        result = await gateway.create_payment(
            provider="cryptobot",
            amount=100,
            order_id="test_123",
            currency="TON"
        )
        print("\n💎 CryptoBot:", result)
        
        # AAIO
        result = await gateway.create_payment(
            provider="aaio",
            amount=1000,
            order_id="test_124",
            currency="RUB"
        )
        print("\n💳 AAIO:", result)
    
    asyncio.run(test_payment())
