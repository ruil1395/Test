"""
Миграция: добавление таблицы платежей (crypto + карты)
"""
import aiosqlite
import asyncio
import os


async def migrate():
    """Добавить таблицу платежей"""
    db_path = os.getenv("DATABASE_URL", "./pedro.db")
    
    async with aiosqlite.connect(db_path) as db:
        # Таблица внешних платежей
        await db.execute("""
            CREATE TABLE IF NOT EXISTS external_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                payment_type TEXT NOT NULL,  -- 'crypto', 'card'
                currency TEXT NOT NULL,      -- 'TON', 'USDT', 'BTC', 'ETH', 'RUB', 'USD'
                amount_requested REAL NOT NULL,
                amount_received REAL DEFAULT 0,
                payment_address TEXT,        -- Crypto адрес для оплаты
                transaction_hash TEXT,
                status TEXT DEFAULT 'pending',  -- pending, completed, failed, expired
                provider TEXT,               -- 'nowpayments', 'stripe', 'tonconnect'
                provider_payment_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # Индексы
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_payments_user ON external_payments(user_id)"
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_payments_status ON external_payments(status)"
        )
        
        # Таблица курсов валют
        await db.execute("""
            CREATE TABLE IF NOT EXISTS exchange_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency TEXT NOT NULL,
                rate_usd REAL NOT NULL,
                rate_pedro REAL NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Добавляем начальные курсы (заглушки, будут обновляться через API)
        rates = [
            ('TON', 2.5, 1),      # 1 TON = $2.5 = 1 PEDRO (примерно)
            ('USDT', 1.0, 0.4),   # 1 USDT = $1 = 0.4 PEDRO
            ('BTC', 45000, 18000),# 1 BTC = $45000
            ('ETH', 2500, 1000),  # 1 ETH = $2500
            ('RUB', 0.011, 0.004),# 1 RUB = $0.011
            ('USD', 1.0, 0.4),    # 1 USD = $1
        ]
        
        for rate in rates:
            await db.execute(
                "INSERT OR REPLACE INTO exchange_rates (currency, rate_usd, rate_pedro) VALUES (?, ?, ?)",
                rate
            )
        
        await db.commit()
        print("✅ Миграция платежей завершена")


if __name__ == "__main__":
    asyncio.run(migrate())
