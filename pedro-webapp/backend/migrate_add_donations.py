"""
Миграция: добавление таблицы донатов
"""
import aiosqlite
import asyncio
import os


async def migrate():
    """Добавить таблицу донатов и цели"""
    db_path = os.getenv("DATABASE_URL", "./pedro.db")
    
    async with aiosqlite.connect(db_path) as db:
        # Таблица донатов
        await db.execute("""
            CREATE TABLE IF NOT EXISTS donations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                message TEXT,
                is_anonymous BOOLEAN DEFAULT 0,
                status TEXT DEFAULT 'completed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # Таблица целей сбора
        await db.execute("""
            CREATE TABLE IF NOT EXISTS donation_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица наград за донаты
        await db.execute("""
            CREATE TABLE IF NOT EXISTS donation_rewards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                min_amount REAL NOT NULL,
                badge_name TEXT NOT NULL,
                badge_icon TEXT,
                bonus_percentage REAL DEFAULT 0
            )
        """)
        
        # Добавляем поле is_donor в users
        cursor = await db.execute("PRAGMA table_info(users)")
        columns = await cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        if "total_donated" not in column_names:
            await db.execute(
                "ALTER TABLE users ADD COLUMN total_donated REAL DEFAULT 0"
            )
            print("✅ Поле total_donated добавлено")
        
        if "donor_badge" not in column_names:
            await db.execute(
                "ALTER TABLE users ADD COLUMN donor_badge TEXT"
            )
            print("✅ Поле donor_badge добавлено")
        
        # Создаём индекс
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_donations_user ON donations(user_id)"
        )
        
        # Добавляем тестовую цель
        await db.execute("""
            INSERT OR IGNORE INTO donation_goals (title, description, target_amount, current_amount)
            VALUES (
                '🚀 Развитие проекта',
                'Сбор на развитие PEDRO Token Rewards',
                10000,
                0
            )
        """)
        
        # Добавляем награды
        rewards = [
            (100, '🥉 Bronze Donor', '🥉', 0),
            (500, '🥈 Silver Donor', '🥈', 5),
            (1000, '🥇 Gold Donor', '🥇', 10),
            (5000, '💎 Diamond Donor', '💎', 20),
        ]
        
        for reward in rewards:
            await db.execute(
                "INSERT OR IGNORE INTO donation_rewards (min_amount, badge_name, badge_icon, bonus_percentage) VALUES (?, ?, ?, ?)",
                reward
            )
        
        await db.commit()
        print("✅ Миграция донатов завершена")


if __name__ == "__main__":
    asyncio.run(migrate())
