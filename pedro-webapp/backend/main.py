from fastapi import FastAPI, HTTPException, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import aiosqlite
import os
import json
from dotenv import load_dotenv

from ton_client import TONClient, PEDRO_MASTER_CONTRACT
from task_verifier import TaskVerifier
from referral_system import ReferralSystem
from withdrawal import PEDROWithdrawal

load_dotenv()

app = FastAPI(title="PEDRO Token Rewards API")

# CORS для Telegram Web App
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация TON клиента
ton_client = TONClient(network=os.getenv("TON_NETWORK", "mainnet"))

# Инициализация верификатора задач
task_verifier = TaskVerifier()

# Инициализация реферальной системы
referral_system = ReferralSystem(base_url="https://t.me/PEDRO_rewards_bot")

# Инициализация системы вывода
withdrawal_system = PEDROWithdrawal()

# Модели данных
class User(BaseModel):
    id: Optional[int] = None
    telegram_id: int
    username: Optional[str] = None
    wallet_address: Optional[str] = None  # TON wallet address
    balance: float = 0.0
    created_at: Optional[str] = None

class UserCreate(BaseModel):
    telegram_id: int
    username: Optional[str] = None

class Task(BaseModel):
    id: Optional[int] = None
    title: str
    description: str
    reward: float
    task_type: str  # 'subscribe', 'invite', 'view', etc.
    required_data: Optional[str] = None  # JSON с доп. данными
    is_active: bool = True

class TaskComplete(BaseModel):
    user_id: int
    task_id: int

class WithdrawRequest(BaseModel):
    user_id: int
    amount: float
    wallet_address: str

class WalletLink(BaseModel):
    telegram_id: int
    wallet_address: str

# Инициализация БД
async def get_db():
    db = await aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db"))
    try:
        yield db
    finally:
        await db.close()

async def init_db():
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Таблица пользователей
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                wallet_address TEXT,
                balance REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица заданий
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                reward REAL NOT NULL,
                task_type TEXT NOT NULL,
                required_data TEXT,
                is_active BOOLEAN DEFAULT 1
            )
        """)
        
        # Таблица выполненных заданий
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                task_id INTEGER NOT NULL,
                status TEXT DEFAULT 'pending',
                completed_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (task_id) REFERENCES tasks(id),
                UNIQUE(user_id, task_id)
            )
        """)
        
        # Таблица транзакций
        await db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                tx_hash TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        await db.commit()

# API эндпоинты
@app.on_event("startup")
async def startup():
    await init_db()

@app.get("/")
async def root():
    return {
        "message": "PEDRO Token Rewards API",
        "status": "running",
        "token_contract": PEDRO_MASTER_CONTRACT
    }

@app.get("/api/token/info")
async def get_token_info():
    """Получить информацию о токене PEDRO"""
    return await ton_client.get_token_info()

@app.post("/api/user", response_model=User)
async def create_or_get_user(user_data: UserCreate):
    """Создать или получить пользователя по Telegram ID"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Проверить существующего
        cursor = await db.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (user_data.telegram_id,)
        )
        row = await cursor.fetchone()
        
        if row:
            return User(
                id=row[0], telegram_id=row[1], username=row[2],
                wallet_address=row[3], balance=row[4], created_at=row[5]
            )
        
        # Создать нового
        await db.execute(
            "INSERT INTO users (telegram_id, username) VALUES (?, ?)",
            (user_data.telegram_id, user_data.username)
        )
        await db.commit()
        
        cursor = await db.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (user_data.telegram_id,)
        )
        row = await cursor.fetchone()
        
        return User(
            id=row[0], telegram_id=row[1], username=row[2],
            wallet_address=row[3], balance=row[4], created_at=row[5]
        )

@app.get("/api/user/{telegram_id}", response_model=User)
async def get_user(telegram_id: int):
    """Получить пользователя по Telegram ID"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="User not found")
        
        return User(
            id=row[0], telegram_id=row[1], username=row[2],
            wallet_address=row[3], balance=row[4], created_at=row[5]
        )

@app.post("/api/user/wallet")
async def link_wallet(wallet_data: WalletLink):
    """Привязать TON кошелек к пользователю"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Проверка формата адреса
        if not wallet_data.wallet_address.startswith(("UQ", "EQ")):
            raise HTTPException(status_code=400, detail="Invalid TON wallet address")
        
        await db.execute(
            "UPDATE users SET wallet_address = ? WHERE telegram_id = ?",
            (wallet_data.wallet_address, wallet_data.telegram_id)
        )
        await db.commit()
        
        return {"status": "success", "message": "Wallet linked successfully"}

@app.get("/api/user/{telegram_id}/balance")
async def get_user_balance(telegram_id: int):
    """Получить баланс пользователя (внутренний + на блокчейне если привязан кошелек)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="User not found")
        
        balance = row[4]  # Внутренний баланс
        wallet_address = row[3]
        
        # Если кошелек привязан, можно проверить баланс в блокчейне
        blockchain_balance = 0.0
        if wallet_address:
            # Получаем адрес jetton wallet и проверяем баланс
            try:
                jetton_wallet = await ton_client.get_jetton_wallet_address(wallet_address)
                if jetton_wallet:
                    blockchain_balance = await ton_client.get_jetton_balance(jetton_wallet)
            except Exception as e:
                print(f"Ошибка получения баланса: {e}")
        
        return {
            "internal_balance": balance,
            "blockchain_balance": blockchain_balance,
            "total": balance + blockchain_balance,
            "wallet_address": wallet_address
        }

@app.get("/api/tasks", response_model=List[Task])
async def get_tasks():
    """Получить все активные задания"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            "SELECT * FROM tasks WHERE is_active = 1"
        )
        rows = await cursor.fetchall()
        
        return [
            Task(
                id=row[0], title=row[1], description=row[2],
                reward=row[3], task_type=row[4], required_data=row[5],
                is_active=bool(row[6])
            )
            for row in rows
        ]

@app.get("/api/user/{user_id}/tasks")
async def get_user_tasks(user_id: int):
    """Получить статус заданий пользователя"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """SELECT ut.task_id, ut.status, ut.completed_at, t.title, t.reward
               FROM user_tasks ut
               JOIN tasks t ON ut.task_id = t.id
               WHERE ut.user_id = ?""",
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        return [
            {
                "task_id": row[0],
                "status": row[1],
                "completed_at": row[2],
                "title": row[3],
                "reward": row[4]
            }
            for row in rows
        ]

@app.post("/api/task/complete")
async def complete_task(data: TaskComplete):
    """Отметить задание как выполненное"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        try:
            # Проверка на дубликат
            cursor = await db.execute(
                "SELECT * FROM user_tasks WHERE user_id = ? AND task_id = ?",
                (data.user_id, data.task_id)
            )
            existing = await cursor.fetchone()
            
            if existing:
                raise HTTPException(status_code=400, detail="Task already completed")
            
            await db.execute(
                """INSERT INTO user_tasks (user_id, task_id, status, completed_at) 
                   VALUES (?, ?, 'pending', ?)""",
                (data.user_id, data.task_id, datetime.utcnow().isoformat())
            )
            await db.commit()
            return {"status": "success", "message": "Task submitted for verification"}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/task/verify/{user_id}/{task_id}")
async def verify_task(user_id: int, task_id: int, verified: bool = True):
    """
    Верифицировать задание (админ/автоматически)
    Если успешно - начислить награду
    """
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Получить информацию о задании
        cursor = await db.execute(
            "SELECT reward FROM tasks WHERE id = ?",
            (task_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Task not found")
        
        reward = row[0]
        
        if verified:
            # Обновить статус
            await db.execute(
                "UPDATE user_tasks SET status = 'verified' WHERE user_id = ? AND task_id = ?",
                (user_id, task_id)
            )
            # Начислить награду
            await db.execute(
                "UPDATE users SET balance = balance + ? WHERE id = ?",
                (reward, user_id)
            )
            await db.commit()
            return {"status": "success", "message": f"{reward} PEDRO начислено"}
        else:
            await db.execute(
                "UPDATE user_tasks SET status = 'rejected' WHERE user_id = ? AND task_id = ?",
                (user_id, task_id)
            )
            await db.commit()
            return {"status": "rejected", "message": "Задание отклонено"}


class TaskVerifyRequest(BaseModel):
    user_id: int
    task_id: int
    task_type: str
    required_data: Optional[dict] = None


@app.post("/api/task/auto-verify")
async def auto_verify_task(request: TaskVerifyRequest):
    """
    Автоматическая верификация задания
    Проверяет подписку на канал/чат через Telegram API
    """
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Получить информацию о пользователе
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (request.user_id,)
        )
        user_row = await cursor.fetchone()
        
        if not user_row:
            raise HTTPException(status_code=404, detail="User not found")
        
        telegram_id = user_row[0]
        
        # Получить информацию о задании
        cursor = await db.execute(
            "SELECT reward, required_data FROM tasks WHERE id = ?",
            (request.task_id,)
        )
        task_row = await cursor.fetchone()
        
        if not task_row:
            raise HTTPException(status_code=404, detail="Task not found")
        
        reward, required_data = task_row
        
        # Автоматическая проверка в зависимости от типа задания
        verified = False
        
        if request.task_type == "subscribe" and required_data:
            required = json.loads(required_data) if isinstance(required_data, str) else required_data
            channel = required.get("channel", "").replace("@", "")
            
            if channel:
                verified = task_verifier.check_channel_subscription(telegram_id, channel)
        
        elif request.task_type == "join" and required_data:
            required = json.loads(required_data) if isinstance(required_data, str) else required_data
            chat = required.get("chat", "").replace("@", "")
            
            if chat:
                verified = task_verifier.check_chat_membership(telegram_id, chat)
        
        elif request.task_type in ["view", "share", "invite"]:
            # Для этих типов пока простая верификация (можно расширить)
            verified = True
        
        if verified:
            # Проверка на дубликат
            cursor = await db.execute(
                "SELECT status FROM user_tasks WHERE user_id = ? AND task_id = ?",
                (request.user_id, request.task_id)
            )
            existing = await cursor.fetchone()
            
            if existing and existing[0] == "verified":
                raise HTTPException(status_code=400, detail="Task already verified")
            
            # Обновить статус
            await db.execute(
                "UPDATE user_tasks SET status = 'verified' WHERE user_id = ? AND task_id = ?",
                (request.user_id, request.task_id)
            )
            # Начислить награду
            await db.execute(
                "UPDATE users SET balance = balance + ? WHERE id = ?",
                (reward, request.user_id)
            )
            await db.commit()
            
            # Отправить уведомление
            task_verifier.send_notification(
                telegram_id,
                f"✅ Задание выполнено!\n\n+{reward} PEDRO зачислено на ваш баланс."
            )
            
            return {"status": "success", "message": f"{reward} PEDRO начислено", "verified": True}
        else:
            raise HTTPException(
                status_code=400,
                detail="Задание не выполнено. Проверьте подписку."
            )


@app.post("/api/admin/task", response_model=Task)
async def create_task(task: Task):
    """Создать новое задание (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """INSERT INTO tasks (title, description, reward, task_type, required_data) 
               VALUES (?, ?, ?, ?, ?)""",
            (task.title, task.description, task.reward, task.task_type, task.required_data)
        )
        await db.commit()
        
        task.id = cursor.lastrowid
        return task

@app.post("/api/withdraw")
async def withdraw_tokens(request: WithdrawRequest):
    """Запрос на вывод токенов PEDRO"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Проверить баланс
        cursor = await db.execute(
            "SELECT balance, wallet_address FROM users WHERE id = ?",
            (request.user_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="User not found")

        balance, user_wallet = row[0], row[1]

        if balance < request.amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")

        # Проверка минимальной суммы
        min_withdrawal = 100
        if request.amount < min_withdrawal:
            raise HTTPException(
                status_code=400,
                detail=f"Минимальная сумма вывода: {min_withdrawal} PEDRO"
            )

        # Создать заявку на вывод через withdrawal систему
        withdrawal_result = await withdrawal_system.create_withdrawal_request(
            user_id=request.user_id,
            amount=request.amount,
            wallet_address=request.wallet_address
        )

        if not withdrawal_result.get("success"):
            raise HTTPException(status_code=400, detail=withdrawal_result.get("error"))

        # Создать транзакцию в БД
        await db.execute(
            """INSERT INTO transactions (user_id, amount, status, tx_hash)
               VALUES (?, ?, 'pending', ?)""",
            (request.user_id, request.amount, withdrawal_result.get("withdrawal_id"))
        )

        # Списать с баланса
        await db.execute(
            "UPDATE users SET balance = balance - ? WHERE id = ?",
            (request.amount, request.user_id)
        )
        await db.commit()

        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (request.user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]

        task_verifier.send_notification(
            user_telegram,
            f"💸 Заявка на вывод создана!\n\n"
            f"Сумма: {request.amount} PEDRO\n"
            f"Кошелек: {request.wallet_address}\n\n"
            f"Транзакция будет обработана в ближайшее время."
        )

        return {
            "status": "success",
            "message": "Withdrawal request created",
            "amount": request.amount,
            "wallet": request.wallet_address,
            "withdrawal_id": withdrawal_result.get("withdrawal_id")
        }


@app.get("/api/withdraw/info")
async def get_withdrawal_info():
    """Получить информацию о системе вывода"""
    return withdrawal_system.get_withdrawal_info()


# ==================== ADMIN PANEL ====================

@app.get("/api/admin/users")
async def get_all_users():
    """Получить всех пользователей (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("SELECT * FROM users ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "telegram_id": row[1],
                "username": row[2],
                "wallet_address": row[3],
                "balance": row[4],
                "created_at": row[5]
            }
            for row in rows
        ]


@app.get("/api/admin/withdrawals")
async def get_all_withdrawals():
    """Получить все заявки на вывод (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("""
            SELECT t.id, t.user_id, t.amount, t.tx_hash, t.status, t.created_at, u.wallet_address
            FROM transactions t
            LEFT JOIN users u ON t.user_id = u.id
            WHERE t.status IN ('pending', 'completed', 'referral_bonus')
            ORDER BY t.created_at DESC
        """)
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "user_id": row[1],
                "amount": row[2],
                "tx_hash": row[3],
                "status": row[4],
                "created_at": row[5],
                "wallet_address": row[6]
            }
            for row in rows
        ]


@app.post("/api/admin/withdrawal/{withdrawal_id}/approve")
async def approve_withdrawal(withdrawal_id: int):
    """Одобрить заявку на вывод (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Найти транзакцию
        cursor = await db.execute(
            "SELECT user_id, amount FROM transactions WHERE id = ?",
            (withdrawal_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Withdrawal not found")
        
        user_id, amount = row
        
        # Обновить статус
        await db.execute(
            "UPDATE transactions SET status = 'completed' WHERE id = ?",
            (withdrawal_id,)
        )
        await db.commit()
        
        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"✅ Ваша заявка на вывод одобрена!\n\n"
            f"Сумма: {amount} PEDRO\n"
            f"Токены будут отправлены на ваш кошелек в ближайшее время."
        )
        
        return {"status": "success", "message": "Заявка одобрена"}


@app.post("/api/admin/withdrawal/{withdrawal_id}/reject")
async def reject_withdrawal(withdrawal_id: int):
    """Отклонить заявку на вывод (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Найти транзакцию
        cursor = await db.execute(
            "SELECT user_id, amount FROM transactions WHERE id = ?",
            (withdrawal_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Withdrawal not found")
        
        user_id, amount = row
        
        # Обновить статус
        await db.execute(
            "UPDATE transactions SET status = 'rejected' WHERE id = ?",
            (withdrawal_id,)
        )
        
        # Вернуть токены на баланс
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE id = ?",
            (amount, user_id)
        )
        await db.commit()
        
        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"❌ Заявка на вывод отклонена\n\n"
            f"Сумма: {amount} PEDRO возвращена на ваш баланс."
        )
        
        return {"status": "success", "message": "Заявка отклонена, токены возвращены"}


@app.delete("/api/admin/task/{task_id}")
async def delete_task(task_id: int):
    """Удалить задание (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        await db.execute(
            "UPDATE tasks SET is_active = 0 WHERE id = ?",
            (task_id,)
        )
        await db.commit()
        return {"status": "success", "message": "Задание удалено"}


@app.get("/api/admin/transactions")
async def get_all_transactions():
    """Получить все транзакции (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("""
            SELECT * FROM transactions ORDER BY created_at DESC LIMIT 100
        """)
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "user_id": row[1],
                "amount": row[2],
                "tx_hash": row[3],
                "status": row[4],
                "created_at": row[5]
            }
            for row in rows
        ]


@app.post("/api/admin/user/{user_id}/block")
async def block_user(user_id: int, reason: dict = None):
    """Заблокировать пользователя (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        await db.execute(
            "UPDATE users SET is_blocked = 1 WHERE id = ?",
            (user_id,)
        )
        await db.commit()
        
        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"🚫 Ваш аккаунт заблокирован\n\n"
            f"Причина: {reason.get('reason', 'Нарушение правил') if reason else 'Нарушение правил'}"
        )
        
        return {"status": "success", "message": "Пользователь заблокирован"}


@app.post("/api/admin/user/{user_id}/unblock")
async def unblock_user(user_id: int):
    """Разблокировать пользователя (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        await db.execute(
            "UPDATE users SET is_blocked = 0 WHERE id = ?",
            (user_id,)
        )
        await db.commit()
        
        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"✅ Ваш аккаунт разблокирован\n\n"
            f"Теперь вы можете пользоваться приложением."
        )
        
        return {"status": "success", "message": "Пользователь разблокирован"}


@app.post("/api/admin/withdrawal/{withdrawal_id}/cancel")
async def cancel_withdrawal(withdrawal_id: int):
    """Отменить транзакцию вывода (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Найти транзакцию
        cursor = await db.execute(
            "SELECT user_id, amount FROM transactions WHERE id = ?",
            (withdrawal_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        user_id, amount = row
        
        # Обновить статус
        await db.execute(
            "UPDATE transactions SET status = 'cancelled' WHERE id = ?",
            (withdrawal_id,)
        )
        
        # Вернуть токены
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE id = ?",
            (amount, user_id)
        )
        await db.commit()
        
        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"⏸️ Транзакция отменена администратором\n\n"
            f"Сумма: {amount} PEDRO возвращена на ваш баланс."
        )
        
        return {"status": "success", "message": "Транзакция отменена"}


@app.post("/api/admin/transaction/{transaction_id}/cancel")
async def cancel_transaction(transaction_id: int):
    """Отменить любую транзакцию (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            "SELECT user_id, amount, status FROM transactions WHERE id = ?",
            (transaction_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        user_id, amount, status = row
        
        if status != 'pending':
            raise HTTPException(status_code=400, detail="Можно отменить только pending транзакции")
        
        await db.execute(
            "UPDATE transactions SET status = 'cancelled' WHERE id = ?",
            (transaction_id,)
        )
        await db.commit()
        
        return {"status": "success", "message": "Транзакция отменена"}


# ==================== DONATIONS ====================

class DonationCreate(BaseModel):
    user_id: int
    amount: float
    message: Optional[str] = None
    is_anonymous: bool = False


class DonationGoalCreate(BaseModel):
    title: str
    description: str
    target_amount: float


@app.post("/api/donate")
async def create_donation(donation: DonationCreate):
    """Создать донат"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Проверка минимальной суммы
        if donation.amount < 10:
            raise HTTPException(status_code=400, detail="Минимальный донат: 10 PEDRO")
        
        # Проверка баланса пользователя
        cursor = await db.execute(
            "SELECT balance FROM users WHERE id = ?",
            (donation.user_id,)
        )
        user = await cursor.fetchone()
        
        if not user or user[0] < donation.amount:
            raise HTTPException(status_code=400, detail="Недостаточно средств")
        
        # Списываем баланс
        await db.execute(
            "UPDATE users SET balance = balance - ? WHERE id = ?",
            (donation.amount, donation.user_id)
        )
        
        # Обновляем total_donated
        await db.execute(
            "UPDATE users SET total_donated = total_donated + ? WHERE id = ?",
            (donation.amount, donation.user_id)
        )
        
        # Создаём донат
        cursor = await db.execute(
            """INSERT INTO donations (user_id, amount, message, is_anonymous, status)
               VALUES (?, ?, ?, ?, 'completed')""",
            (donation.user_id, donation.amount, donation.message, donation.is_anonymous)
        )
        
        # Обновляем текущую сумму цели
        await db.execute(
            "UPDATE donation_goals SET current_amount = current_amount + ? WHERE is_active = 1",
            (donation.amount,)
        )
        
        # Проверяем награды
        cursor = await db.execute(
            "SELECT badge_name, badge_icon, bonus_percentage FROM donation_rewards WHERE min_amount <= ? ORDER BY min_amount DESC LIMIT 1",
            (donation.amount,)
        )
        reward = await cursor.fetchone()
        
        badge = None
        if reward:
            badge = reward[0]
            icon = reward[1]
            bonus = reward[2]
            
            # Выдаём бейдж
            await db.execute(
                "UPDATE users SET donor_badge = ? WHERE id = ?",
                (f"{icon} {badge}", donation.user_id)
            )
            
            # Начисляем бонус (процент от доната)
            if bonus > 0:
                bonus_amount = donation.amount * (bonus / 100)
                await db.execute(
                    "UPDATE users SET balance = balance + ? WHERE id = ?",
                    (bonus_amount, donation.user_id)
                )
        
        await db.commit()
        
        # Отправляем уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (donation.user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        thank_you_msg = f"💎 Спасибо за донат {donation.amount} PEDRO!\n\n"
        if badge:
            thank_you_msg += f"🏆 Вы получили бейдж: {badge}"
        if reward and reward[2] > 0:
            thank_you_msg += f"\n🎁 Бонус: +{reward[2]}% ({bonus_amount} PEDRO)"
        
        task_verifier.send_notification(user_telegram, thank_you_msg)
        
        return {
            "status": "success",
            "message": "Донат отправлен! Спасибо!",
            "badge": badge
        }


@app.get("/api/donations")
async def get_donations(limit: int = 50):
    """Получить последние донаты (публично)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("""
            SELECT d.amount, d.message, d.is_anonymous, d.created_at,
                   u.username, u.donor_badge
            FROM donations d
            LEFT JOIN users u ON d.user_id = u.id
            WHERE d.is_anonymous = 0
            ORDER BY d.created_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = await cursor.fetchall()
        
        return [
            {
                "amount": row[0],
                "message": row[1],
                "username": row[4] if row[2] == 0 else "Аноним",
                "badge": row[5] if row[2] == 0 else None,
                "created_at": row[3]
            }
            for row in rows
        ]


@app.get("/api/donations/top")
async def get_top_donors(limit: int = 10):
    """Получить топ донатеров"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("""
            SELECT id, username, total_donated, donor_badge
            FROM users
            WHERE total_donated > 0
            ORDER BY total_donated DESC
            LIMIT ?
        """, (limit,))
        
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "username": row[1] or f"User#{row[0]}",
                "total_donated": row[2],
                "badge": row[3],
                "rank": idx + 1
            }
            for idx, row in enumerate(rows)
        ]


@app.get("/api/donations/goals")
async def get_donation_goals():
    """Получить активные цели сбора"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("""
            SELECT id, title, description, target_amount, current_amount
            FROM donation_goals
            WHERE is_active = 1
            ORDER BY id DESC
        """)
        
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "title": row[1],
                "description": row[2],
                "target_amount": row[3],
                "current_amount": row[4],
                "progress": round((row[4] / row[3]) * 100, 2) if row[3] > 0 else 0
            }
            for row in rows
        ]


@app.post("/api/admin/donation/goal")
async def create_donation_goal(goal: DonationGoalCreate):
    """Создать цель сбора (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """INSERT INTO donation_goals (title, description, target_amount)
               VALUES (?, ?, ?)""",
            (goal.title, goal.description, goal.target_amount)
        )
        await db.commit()
        
        return {"status": "success", "id": cursor.lastrowid}


@app.get("/api/admin/donations")
async def get_all_donations():
    """Получить все донаты (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute("""
            SELECT d.id, d.user_id, d.amount, d.message, d.is_anonymous, d.created_at,
                   u.username, u.telegram_id
            FROM donations d
            LEFT JOIN users u ON d.user_id = u.id
            ORDER BY d.created_at DESC
        """)
        
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "user_id": row[1],
                "amount": row[2],
                "message": row[3],
                "is_anonymous": row[4],
                "created_at": row[5],
                "username": row[6],
                "telegram_id": row[7]
            }
            for row in rows
        ]


# ==================== PAYMENTS (CRYPTO + CARDS) ====================

class PaymentCreate(BaseModel):
    user_id: int
    amount_pedro: float
    currency: str  # TON, USDT, BTC, ETH, USD, EUR
    payment_type: str  # 'crypto' или 'card'


class PaymentConfirm(BaseModel):
    payment_id: int
    transaction_hash: Optional[str] = None


from payment_gateway import PaymentGateway

payment_gateway = PaymentGateway()


@app.get("/api/payment/rates")
async def get_payment_rates():
    """Получить актуальные курсы валют"""
    rates = await payment_gateway.get_exchange_rates()
    pedro_price_usd = 0.4  # 1 PEDRO = $0.4
    
    return {
        "pedro_price_usd": pedro_price_usd,
        "rates": rates,
        "conversion": {
            "TON": round(pedro_price_usd / rates.get('TON', 2.5), 4),
            "USDT": round(pedro_price_usd / rates.get('USDT', 1), 2),
            "BTC": round(pedro_price_usd / rates.get('BTC', 45000), 8),
            "ETH": round(pedro_price_usd / rates.get('ETH', 2500), 6),
        }
    }


@app.get("/api/payment/currencies")
async def get_payment_currencies():
    """Получить список поддерживаемых валют"""
    return {
        "currencies": payment_gateway.get_supported_currencies()
    }


@app.post("/api/payment/create")
async def create_payment(payment: PaymentCreate):
    """Создать платеж"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Проверка баланса не нужна - это внешний платеж
        
        # Создаем запись о платеже
        expires_at = datetime.now() + timedelta(minutes=30)  # 30 минут на оплату
        
        if payment.payment_type == 'crypto':
            # Создаем крипто платеж
            result = await payment_gateway.create_crypto_payment(
                user_id=payment.user_id,
                amount_pedro=payment.amount_pedro,
                currency=payment.currency
            )
        else:
            # Создаем платеж картой
            result = await payment_gateway.create_card_payment(
                user_id=payment.user_id,
                amount_pedro=payment.amount_pedro,
                currency=payment.currency
            )
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error'))
        
        # Сохраняем в БД
        cursor = await db.execute(
            """INSERT INTO external_payments 
               (user_id, payment_type, currency, amount_requested, payment_address, 
                status, provider, provider_payment_id, expires_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                payment.user_id,
                payment.payment_type,
                payment.currency,
                payment.amount_pedro,
                result.get('pay_address', result.get('payment_url')),
                'pending',
                result.get('mode', 'direct'),
                result.get('payment_id'),
                expires_at
            )
        )
        
        await db.commit()
        
        return {
            "success": True,
            "payment_id": cursor.lastrowid,
            **result
        }


@app.get("/api/payment/{payment_id}")
async def get_payment_status(payment_id: int):
    """Получить статус платежа"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """SELECT * FROM external_payments WHERE id = ?""",
            (payment_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Платеж не найден")
        
        return {
            "id": row[0],
            "user_id": row[1],
            "payment_type": row[2],
            "currency": row[3],
            "amount_requested": row[4],
            "amount_received": row[5],
            "payment_address": row[6],
            "transaction_hash": row[7],
            "status": row[8],
            "created_at": row[10],
            "expires_at": row[11]
        }


@app.post("/api/payment/{payment_id}/confirm")
async def confirm_payment(payment_id: int, confirm: PaymentConfirm):
    """Подтвердить платеж (для прямых переводов) - отправляет на проверку админу"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Получить платеж
        cursor = await db.execute(
            """SELECT * FROM external_payments WHERE id = ? AND status = 'pending'""",
            (payment_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Платеж не найден или уже подтвержден")
        
        user_id, amount_pedro = row[1], row[4]
        
        # Обновляем статус на "на проверке" (не completed!)
        await db.execute(
            """UPDATE external_payments 
               SET status = 'awaiting_verification', transaction_hash = ?
               WHERE id = ?""",
            (confirm.transaction_hash, payment_id)
        )
        await db.commit()
        
        # Отправляем уведомление пользователю
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"⏳ Платеж отправлен на проверку!\n\n"
            f"Сумма: {amount_pedro} PEDRO\n"
            f"Хэш транзакции: {confirm.transaction_hash[:20]}...\n\n"
            f"Администратор проверит и начислит токены в течение 15 минут."
        )
        
        # Отправляем уведомление админу
        admin_id = os.getenv("ADMIN_TELEGRAM_ID")
        if admin_id:
            task_verifier.send_notification(
                int(admin_id),
                f"🔔 Новый платеж на проверке!\n\n"
                f"Пользователь: {user_telegram}\n"
                f"Сумма: {amount_pedro} PEDRO\n"
                f"Хэш: {confirm.transaction_hash}\n\n"
                f"Проверьте в админ панели!"
            )
        
        return {
            "success": True,
            "message": "Платеж отправлен на проверку. Ожидайте подтверждения админа.",
            "status": "awaiting_verification"
        }


@app.get("/api/payment/user/{user_id}")
async def get_user_payments(user_id: int):
    """Получить платежи пользователя"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """SELECT * FROM external_payments WHERE user_id = ? ORDER BY created_at DESC LIMIT 50""",
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "payment_type": row[2],
                "currency": row[3],
                "amount_requested": row[4],
                "status": row[8],
                "created_at": row[10],
                "expires_at": row[11]
            }
            for row in rows
        ]


@app.post("/api/admin/payment/{payment_id}/approve")
async def approve_payment(payment_id: int):
    """Одобрить платеж и начислить токены (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """SELECT user_id, amount_requested FROM external_payments 
               WHERE id = ? AND status = 'awaiting_verification'""",
            (payment_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Платеж не найден или уже обработан")
        
        user_id, amount_pedro = row
        
        # Одобрить платеж и начислить токены
        await db.execute(
            """UPDATE external_payments SET status = 'completed', completed_at = CURRENT_TIMESTAMP
               WHERE id = ?""",
            (payment_id,)
        )
        
        # Начислить PEDRO пользователю
        await db.execute(
            """UPDATE users SET balance = balance + ? WHERE id = ?""",
            (amount_pedro, user_id)
        )
        
        # Обновить цель сбора
        await db.execute(
            """UPDATE donation_goals SET current_amount = current_amount + ? WHERE is_active = 1""",
            (amount_pedro,)
        )
        
        await db.commit()
        
        # Отправить уведомление пользователю
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"✅ Платеж подтвержден!\n\n"
            f"Вам начислено: {amount_pedro} PEDRO\n"
            f"Спасибо за поддержку проекта! 💎"
        )
        
        return {"success": True, "message": f"{amount_pedro} PEDRO начислено!"}


@app.post("/api/admin/payment/{payment_id}/reject")
async def reject_payment(payment_id: int):
    """Отклонить платеж и вернуть токены (админ)"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            """SELECT user_id, amount_requested FROM external_payments 
               WHERE id = ? AND status = 'awaiting_verification'""",
            (payment_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Платеж не найден или уже обработан")
        
        user_id, amount_pedro = row
        
        # Отклонить платеж
        await db.execute(
            """UPDATE external_payments SET status = 'rejected', completed_at = CURRENT_TIMESTAMP
               WHERE id = ?""",
            (payment_id,)
        )
        await db.commit()
        
        # Отправить уведомление пользователю
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (user_id,)
        )
        user_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            user_telegram,
            f"❌ Платеж отклонен\n\n"
            f"Сумма: {amount_pedro} PEDRO не была начислена.\n"
            f"Если вы считаете что это ошибка, обратитесь к администратору."
        )
        
        return {"success": True, "message": "Платеж отклонен"}


@app.post("/api/withdraw/process/{withdrawal_id}")
async def process_withdrawal(withdrawal_id: str):
    """
    Обработать заявку на вывод (админ/автоматически)
    Реальная отправка токенов через TON
    """
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Найти транзакцию
        cursor = await db.execute(
            "SELECT user_id, amount FROM transactions WHERE tx_hash = ?",
            (withdrawal_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Withdrawal not found")

        user_id, amount = row

        # Получить адрес кошелька пользователя
        cursor = await db.execute(
            "SELECT wallet_address FROM users WHERE id = ?",
            (user_id,)
        )
        wallet_row = await cursor.fetchone()

        if not wallet_row or not wallet_row[0]:
            raise HTTPException(status_code=400, detail="User wallet not found")

        wallet_address = wallet_row[0]

        # Обработать вывод через withdrawal систему
        result = await withdrawal_system.process_withdrawal(
            withdrawal_id=withdrawal_id,
            amount=amount,
            to_address=wallet_address
        )

        if result.get("success"):
            # Обновить статус транзакции
            await db.execute(
                "UPDATE transactions SET status = 'completed', tx_hash = ? WHERE tx_hash = ?",
                (result.get("tx_hash"), withdrawal_id)
            )
            await db.commit()

            # Отправить уведомление
            cursor = await db.execute(
                "SELECT telegram_id FROM users WHERE id = ?",
                (user_id,)
            )
            user_telegram = (await cursor.fetchone())[0]

            task_verifier.send_notification(
                user_telegram,
                f"✅ Токены отправлены!\n\n"
                f"Сумма: {amount} PEDRO\n"
                f"TX Hash: {result.get('tx_hash')}"
            )

            return result
        else:
            raise HTTPException(status_code=400, detail=result.get("error"))

@app.get("/api/transactions/{user_id}")
async def get_user_transactions(user_id: int):
    """Получить историю транзакций пользователя"""
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        cursor = await db.execute(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = await cursor.fetchall()

        return [
            {
                "id": row[0],
                "user_id": row[1],
                "amount": row[2],
                "tx_hash": row[3],
                "status": row[4],
                "created_at": row[5]
            }
            for row in rows
        ]


# ==================== REFERAL SYSTEM ====================

class ReferralLinkResponse(BaseModel):
    referral_code: str
    referral_link: str
    total_referrals: int
    earned: float


@app.get("/api/referral/{telegram_id}")
async def get_referral_info(telegram_id: int):
    """
    Получить реферальную ссылку и статистику пользователя
    """
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Получить пользователя
        cursor = await db.execute(
            "SELECT id, username FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        user_row = await cursor.fetchone()
        
        if not user_row:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_id, username = user_row
        
        # Сгенерировать реферальный код
        referral_code = referral_system.generate_referral_code(user_id, username)
        referral_link = referral_system.generate_referral_link(user_id, username, referral_code)
        
        # Посчитать рефералов
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE referrer_id = ?",
            (user_id,)
        )
        ref_count = (await cursor.fetchone())[0]
        
        # Посчитать заработано
        cursor = await db.execute(
            "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND status = 'referral_bonus'",
            (user_id,)
        )
        result = await cursor.fetchone()
        earned = result[0] or 0.0
        
        return ReferralLinkResponse(
            referral_code=referral_code,
            referral_link=referral_link,
            total_referrals=ref_count,
            earned=earned
        )


@app.post("/api/referral/activate")
async def activate_referral(referred_id: int, referral_code: str):
    """
    Активировать реферальную ссылку (когда новый пользователь нажал /start)
    """
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Найти пригласившего по коду (упрощённо - ищем по username)
        # В реальной системе нужно хранить коды в базе
        
        # Для демо - просто находим любого пользователя с заданиями
        cursor = await db.execute(
            "SELECT id FROM users WHERE telegram_id != ?",
            (referred_id,)
        )
        referrer_row = await cursor.fetchone()
        
        if not referrer_row:
            return {"status": "success", "message": "Реферал активирован", "bonus": 0}
        
        referrer_id = referrer_row[0]
        
        # Проверка валидности
        valid, message = referral_system.validate_referral(referrer_id, referred_id)
        
        if not valid:
            raise HTTPException(status_code=400, detail=message)
        
        # Проверка что ещё не активирован
        cursor = await db.execute(
            "SELECT referrer_id FROM users WHERE id = ?",
            (referred_id,)
        )
        existing = await cursor.fetchone()
        
        if existing and existing[0]:
            raise HTTPException(status_code=400, detail="Реферал уже активирован")
        
        # Привязать реферала
        await db.execute(
            "UPDATE users SET referrer_id = ? WHERE id = ?",
            (referrer_id, referred_id)
        )
        
        # Начислить бонус пригласившему
        invite_bonus = referral_system.get_reward_for_action('invite')
        
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE id = ?",
            (invite_bonus, referrer_id)
        )
        
        # Записать транзакцию
        await db.execute(
            """INSERT INTO transactions (user_id, amount, status, tx_hash)
               VALUES (?, ?, 'referral_bonus', ?)""",
            (referrer_id, invite_bonus, f"referral_{referral_code}")
        )
        
        await db.commit()
        
        # Отправить уведомление
        cursor = await db.execute(
            "SELECT telegram_id FROM users WHERE id = ?",
            (referrer_id,)
        )
        referrer_telegram = (await cursor.fetchone())[0]
        
        task_verifier.send_notification(
            referrer_telegram,
            f"🎉 Ваш друг присоединился!\n\n+{invite_bonus} PEDRO зачислено на ваш баланс."
        )
        
        return {
            "status": "success",
            "message": f"Реферал активирован. Бонус: {invite_bonus} PEDRO",
            "bonus": invite_bonus
        }


@app.get("/api/referrals/{telegram_id}/list")
async def get_referrals_list(telegram_id: int):
    """
    Получить список рефералов пользователя
    """
    async with aiosqlite.connect(os.getenv("DATABASE_URL", "./pedro.db")) as db:
        # Получить ID пользователя
        cursor = await db.execute(
            "SELECT id FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        user_row = await cursor.fetchone()
        
        if not user_row:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_id = user_row[0]
        
        # Получить список рефералов
        cursor = await db.execute(
            """SELECT u.telegram_id, u.username, u.created_at
               FROM users u
               WHERE u.referrer_id = ?
               ORDER BY u.created_at DESC""",
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        return [
            {
                "telegram_id": row[0],
                "username": row[1],
                "joined_at": row[2]
            }
            for row in rows
        ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
