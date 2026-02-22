"""
Платежный шлюз для приема донатов
Поддержка: Crypto (TON, USDT, BTC, ETH), Карты (Visa, MC)
"""
import asyncio
import httpx
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict
from dotenv import load_dotenv

load_dotenv()


class PaymentGateway:
    """Шлюз для приема платежей"""
    
    def __init__(self):
        # NOWPayments API (криптовалюты)
        self.nowpayments_api_key = os.getenv("NOWPAYMENTS_API_KEY", "")
        self.nowpayments_url = "https://api.nowpayments.io/v1"
        
        # Stripe API (карты)
        self.stripe_secret_key = os.getenv("STRIPE_SECRET_KEY", "")
        self.stripe_url = "https://api.stripe.com/v1"
        
        # TON Connect (прямые переводы)
        self.ton_wallet_address = os.getenv("TON_WALLET_ADDRESS", "")
        
        # Курсы валют
        self.exchange_rates = {}
    
    async def get_exchange_rates(self) -> Dict:
        """Получить актуальные курсы валют"""
        try:
            async with httpx.AsyncClient() as client:
                # CoinGecko API для курсов
                response = await client.get(
                    "https://api.coingecko.com/api/v3/simple/price",
                    params={
                        "ids": "the-open-network,tether,bitcoin,ethereum",
                        "vs_currencies": "usd"
                    },
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.exchange_rates = {
                        'TON': data.get('the-open-network', {}).get('usd', 2.5),
                        'USDT': 1.0,
                        'BTC': data.get('bitcoin', {}).get('usd', 45000),
                        'ETH': data.get('ethereum', {}).get('usd', 2500),
                    }
                    return self.exchange_rates
        except Exception as e:
            print(f"Ошибка получения курсов: {e}")
        
        # Возвращаем значения по умолчанию
        return {
            'TON': 2.5,
            'USDT': 1.0,
            'BTC': 45000,
            'ETH': 2500,
        }
    
    async def create_crypto_payment(
        self,
        user_id: int,
        amount_pedro: float,
        currency: str,
        user_wallet: Optional[str] = None
    ) -> Dict:
        """
        Создать крипто платеж через NOWPayments
        
        Args:
            user_id: ID пользователя
            amount_pedro: Сумма в PEDRO
            currency: Валюта (TON, USDT, BTC, ETH)
            user_wallet: Кошелек пользователя (опционально)
        
        Returns:
            Данные для оплаты
        """
        if not self.nowpayments_api_key:
            # Режим без API ключа - генерируем адрес для прямого перевода
            return self._create_direct_payment(user_id, amount_pedro, currency)
        
        try:
            # Получаем курсы
            rates = await self.get_exchange_rates()
            
            if currency not in rates:
                return {"success": False, "error": "Неподдерживаемая валюта"}
            
            # Конвертируем PEDRO в USD затем в криптовалюту
            amount_usd = amount_pedro * 0.4  # 1 PEDRO = $0.4 (примерно)
            amount_crypto = amount_usd / rates[currency]
            
            # Создаем платеж в NOWPayments
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.nowpayments_url}/invoice",
                    headers={
                        "x-api-key": self.nowpayments_api_key,
                        "Content-Type": "application/json"
                    },
                    json={
                        "price_amount": amount_crypto,
                        "price_currency": currency.upper(),
                        "pay_currency": currency.upper(),
                        "order_id": f"donate_{user_id}_{uuid.uuid4().hex[:8]}",
                        "order_description": f"Donation {amount_pedro} PEDRO",
                        "success_url": f"https://your-app.com/donate/success",
                        "cancel_url": f"https://your-app.com/donate/cancel"
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "payment_id": data.get("id"),
                        "payment_url": data.get("invoice_url"),
                        "pay_address": data.get("pay_address"),
                        "amount": data.get("price_amount"),
                        "currency": currency,
                        "expires_at": data.get("expiration_estimate_date")
                    }
                else:
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _create_direct_payment(
        self,
        user_id: int,
        amount_pedro: float,
        currency: str
    ) -> Dict:
        """Создать прямой платеж (без API)"""
        rates = {
            'TON': 2.5,
            'USDT': 1.0,
            'BTC': 45000,
            'ETH': 2500,
        }
        
        if currency not in rates:
            return {"success": False, "error": "Неподдерживаемая валюта"}
        
        amount_usd = amount_pedro * 0.4
        amount_crypto = amount_usd / rates[currency]
        
        # Используем адрес из конфига или заглушку
        pay_address = self.ton_wallet_address if self.ton_wallet_address else "EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI"
        
        return {
            "success": True,
            "mode": "direct",
            "currency": currency,
            "amount": round(amount_crypto, 6),
            "pay_address": pay_address,
            "amount_pedro": amount_pedro,
            "instruction": f"Отправьте {amount_crypto} {currency} на адрес {pay_address}"
        }
    
    async def create_card_payment(
        self,
        user_id: int,
        amount_pedro: float,
        currency: str = 'USD'
    ) -> Dict:
        """
        Создать платеж картой через Stripe
        
        Args:
            user_id: ID пользователя
            amount_pedro: Сумма в PEDRO
            currency: Валюта (USD, EUR, RUB)
        
        Returns:
            Данные для оплаты
        """
        amount_usd = amount_pedro * 0.4  # Конвертация в USD
        
        if not self.stripe_secret_key:
            # Режим без API - генерируем инструкцию
            return {
                "success": True,
                "mode": "manual",
                "amount_usd": amount_usd,
                "instruction": f"Для оплаты картой перейдите по ссылке: https://buy.stripe.com/your-link"
            }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.stripe_url}/payment_links",
                    auth=(self.stripe_secret_key, ""),
                    data={
                        "line_items[0][price_data][currency]": currency.lower(),
                        "line_items[0][price_data][product_data][name]": f"Donation {amount_pedro} PEDRO",
                        "line_items[0][price_data][unit_amount]": int(amount_usd * 100),  # В центах
                        "line_items[0][quantity]": 1,
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "payment_url": data.get("url"),
                        "payment_id": data.get("id"),
                        "amount": amount_usd,
                        "currency": currency
                    }
                else:
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def check_payment_status(
        self,
        payment_id: str,
        provider: str
    ) -> Dict:
        """Проверить статус платежа"""
        try:
            if provider == 'nowpayments':
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        f"{self.nowpayments_url}/invoice/{payment_id}",
                        headers={"x-api-key": self.nowpayments_api_key},
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        return {
                            "status": data.get("payment_status"),
                            "amount_received": data.get("pay_amount"),
                            "transaction_hash": data.get("payin_hash")
                        }
            
            elif provider == 'stripe':
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        f"{self.stripe_url}/payment_links/{payment_id}",
                        auth=(self.stripe_secret_key, ""),
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        return {
                            "status": "completed" if data.get("active") else "pending",
                            "amount": data.get("amount")
                        }
                        
        except Exception as e:
            print(f"Ошибка проверки статуса: {e}")
        
        return {"status": "unknown"}
    
    def get_supported_currencies(self) -> list:
        """Получить список поддерживаемых валют"""
        return [
            {"code": "TON", "name": "Toncoin", "type": "crypto", "icon": "💎"},
            {"code": "USDT", "name": "Tether (TRC20)", "type": "crypto", "icon": "💵"},
            {"code": "BTC", "name": "Bitcoin", "type": "crypto", "icon": "₿"},
            {"code": "ETH", "name": "Ethereum", "type": "crypto", "icon": "Ξ"},
            {"code": "USD", "name": "US Dollar", "type": "card", "icon": "💳"},
            {"code": "EUR", "name": "Euro", "type": "card", "icon": "💳"},
            {"code": "RUB", "name": "Russian Ruble", "type": "card", "icon": "💳"},
        ]


# Пример использования
if __name__ == "__main__":
    gateway = PaymentGateway()
    
    async def test():
        # Получить курсы
        rates = await gateway.get_exchange_rates()
        print("💱 Курсы валют:", rates)
        
        # Создать крипто платеж
        payment = await gateway.create_crypto_payment(
            user_id=1,
            amount_pedro=100,
            currency="TON"
        )
        print("💎 Крипто платеж:", payment)
        
        # Создать платеж картой
        card_payment = await gateway.create_card_payment(
            user_id=1,
            amount_pedro=100,
            currency="USD"
        )
        print("💳 Платеж картой:", card_payment)
        
        # Поддерживаемые валюты
        currencies = gateway.get_supported_currencies()
        print("💰 Валюты:", currencies)
    
    asyncio.run(test())
