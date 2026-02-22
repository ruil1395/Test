# 🪙 PEDRO Token Rewards - Telegram Web App

Telegram Web App для распределения токенов **PEDRO** в сети TON за выполнение заданий.

## 🎯 Возможности

- ✅ **Система заданий** — подписки, приглашения, просмотры
- ✅ **Баланс токенов** — учёт PEDRO токенов пользователей
- ✅ **TON интеграция** — работа с Jetton токеном PEDRO
- ✅ **Привязка кошелька** — TON адреса для вывода
- ✅ **Вывод токенов** — заявки на вывод PEDRO
- ✅ **Telegram Web App** — полный интерфейс в Telegram
- ✅ **История транзакций** — все операции пользователя

## 📁 Структура проекта

```
pedro-webapp/
├── backend/
│   ├── main.py           # FastAPI сервер (REST API)
│   ├── bot.py            # Telegram бот
│   ├── ton_client.py     # TON клиент для работы с PEDRO
│   ├── create_tasks.py   # Скрипт создания тестовых заданий
│   ├── requirements.txt  # Python зависимости
│   └── .env              # Конфигурация
├── frontend/
│   └── index.html        # Web App интерфейс
├── start.sh              # Скрипт быстрого запуска
└── README.md
```

## 🔧 Установка

### 1. Быстрый старт

```bash
cd /workspaces/Test/pedro-webapp
chmod +x start.sh
./start.sh
```

### 2. Ручная установка

```bash
cd pedro-webapp/backend

# Копирование конфига
cp .env.example .env

# Установка зависимостей
pip install -r requirements.txt
```

### 3. Настройка `.env`

Откройте `backend/.env` и заполните:

```env
# Telegram Bot Token (получить у @BotFather)
TELEGRAM_BOT_TOKEN=1234567890:AAH...

# Web App URL (будет после деплоя или ngrok)
WEB_APP_URL=https://your-app.ngrok.io

# TON настройки
TON_NETWORK=mainnet
PEDRO_TOKEN_CONTRACT_ADDRESS=EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI

# База данных
DATABASE_URL=./pedro.db

# Секретный ключ
SECRET_KEY=your_secret_key_here

# Ваш Telegram ID (для админки)
ADMIN_TELEGRAM_ID=123456789
```

## 🚀 Запуск

### Вариант 1: Через скрипт
```bash
./start.sh
```

### Вариант 2: По отдельности

**Терминал 1 - API сервер:**
```bash
cd backend
python main.py
```

**Терминал 2 - Telegram бот:**
```bash
cd backend
python bot.py
```

**Терминал 3 - Frontend (для тестов):**
```bash
cd frontend
python -m http.server 5173
```

### Вариант 3: Создание тестовых заданий
```bash
cd backend
python create_tasks.py
```

## 📱 Настройка Telegram Bot

1. **Создайте бота:**
   - Откройте [@BotFather](https://t.me/BotFather)
   - Отправьте `/newbot`
   - Следуйте инструкциям
   - Скопируйте токен

2. **Настройте Web App:**
   - В @BotFather: `/mybots` → ваш бот
   - **Bot Settings** → **Menu Button** → **Configure Menu Button**
   - Отправьте ссылку на Web App (например: `https://your-domain.com` или `https://your-app.ngrok.io`)

3. **Для локальной разработки:**
   ```bash
   # Установите ngrok
   ngrok http 8000  # для API
   ngrok http 5173  # для фронтенда
   ```

## 🔐 TON Интеграция

### Адрес контракта PEDRO
```
EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI
```

### Что реализовано:
- ✅ Получение баланса PEDRO на кошельке
- ✅ Получение адреса jetton wallet
- ✅ Информация о токене
- ⏳ Отправка токенов (требует приватный ключ)
- ⏳ Верификация транзакций

## 📡 API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| `GET` | `/` | Статус API |
| `GET` | `/api/token/info` | Информация о токене PEDRO |
| `POST` | `/api/user` | Создать/получить пользователя |
| `GET` | `/api/user/{id}` | Получить пользователя |
| `POST` | `/api/user/wallet` | Привязать TON кошелек |
| `GET` | `/api/user/{id}/balance` | Получить баланс |
| `GET` | `/api/tasks` | Получить все задания |
| `GET` | `/api/user/{id}/tasks` | Задания пользователя |
| `POST` | `/api/task/complete` | Выполнить задание |
| `POST` | `/api/task/verify/{uid}/{tid}` | Верифицировать задание |
| `POST` | `/api/admin/task` | Создать задание (админ) |
| `POST` | `/api/withdraw` | Вывод токенов |
| `GET` | `/api/transactions/{id}` | История транзакций |

## 🎨 Интерфейс

Web App включает 3 вкладки:

1. **📋 Задания** — список доступных заданий, статистика
2. **👛 Кошелек** — привязка TON, вывод токенов
3. **📜 История** — все транзакции пользователя

## 🛠 Технологии

- **Backend:** FastAPI, aiogram, aiosqlite
- **Frontend:** HTML/CSS/JS, Telegram Web App SDK
- **Database:** SQLite (можно заменить на PostgreSQL)
- **TON:** pytoniq, httpx для RPC вызовов

## ⚙️ Для продакшена

- [ ] Замените SQLite на **PostgreSQL**
- [ ] Настройте **HTTPS** (Let's Encrypt)
- [ ] Добавьте **валидацию initData** от Telegram
- [ ] Реализуйте верификацию заданий через **Telegram API**
- [ ] Настройте **отправку токенов** через приватный ключ
- [ ] Добавьте **логирование** и **мониторинг**
- [ ] Настройте **резервное копирование** БД

## 📝 Лицензия

MIT

## 🆘 Поддержка

Если возникли вопросы:
1. Проверьте логи сервера
2. Убедитесь что `.env` настроен правильно
3. Проверьте подключение к Telegram API

---

**PEDRO Token** — `EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI`
