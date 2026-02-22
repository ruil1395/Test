"""
Миграция: добавление поля is_blocked в таблицу users
"""
import aiosqlite
import asyncio
import os


async def migrate():
    """Добавить поле is_blocked"""
    db_path = os.getenv("DATABASE_URL", "./pedro.db")
    
    async with aiosqlite.connect(db_path) as db:
        # Проверить существует ли колонка
        cursor = await db.execute("PRAGMA table_info(users)")
        columns = await cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        if "is_blocked" not in column_names:
            # Добавить колонку
            await db.execute(
                "ALTER TABLE users ADD COLUMN is_blocked BOOLEAN DEFAULT 0"
            )
            await db.commit()
            print("✅ Поле is_blocked добавлено")
        else:
            print("ℹ️ Поле is_blocked уже существует")
        
        print("✅ Миграция завершена")


if __name__ == "__main__":
    asyncio.run(migrate())
