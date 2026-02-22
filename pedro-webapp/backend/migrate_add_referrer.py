"""
Миграция: добавление поля referrer_id в таблицу users
"""
import aiosqlite
import asyncio
import os


async def migrate():
    """Добавить поле referrer_id"""
    db_path = os.getenv("DATABASE_URL", "./pedro.db")
    
    async with aiosqlite.connect(db_path) as db:
        # Проверить существует ли колонка
        cursor = await db.execute("PRAGMA table_info(users)")
        columns = await cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        if "referrer_id" not in column_names:
            # Добавить колонку
            await db.execute(
                "ALTER TABLE users ADD COLUMN referrer_id INTEGER REFERENCES users(id)"
            )
            await db.commit()
            print("✅ Поле referrer_id добавлено")
        else:
            print("ℹ️ Поле referrer_id уже существует")
        
        # Проверить индекс для referrer_id
        cursor = await db.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_referrer_id'")
        index = await cursor.fetchone()
        
        if not index:
            # Создать индекс
            await db.execute(
                "CREATE INDEX idx_referrer_id ON users(referrer_id)"
            )
            await db.commit()
            print("✅ Индекс idx_referrer_id создан")
        else:
            print("ℹ️ Индекс уже существует")
        
        print("✅ Миграция завершена")


if __name__ == "__main__":
    asyncio.run(migrate())
