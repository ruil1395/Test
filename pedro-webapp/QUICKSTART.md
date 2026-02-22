# 🚀 Быстрый старт PEDRO Token Rewards

## ✅ Что уже сделано

- [x] Проект создан в `/workspaces/Test/pedro-webapp/`
- [x] Все зависимости установлены
- [x] Адрес контракта PEDRO добавлен: `EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI`
- [x] TON клиент настроен для работы с PEDRO

## 📝 Следующие шаги

### 1. Получите Telegram Bot Token

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Придумайте имя и username для бота
4. Скопируйте полученный токен (выглядит как `1234567890:AAH...`)

### 2. Настройте .env файл

```bash
cd /workspaces/Test/pedro-webapp/backend
cp .env.example .env
```

Откройте `.env` и добавьте токен:

```env
TELEGRAM_BOT_TOKEN=1234567890:AAH...
WEB_APP_URL=https://your-app.ngrok.io
TON_NETWORK=mainnet
PEDRO_TOKEN_CONTRACT_ADDRESS=EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI
DATABASE_URL=./pedro.db
SECRET_KEY=your_secret_key_here
ADMIN_TELEGRAM_ID=ваш_telegram_id
```

### 3. Запустите проект

**Вариант A: Через скрипт**
```bash
cd /workspaces/Test/pedro-webapp
./start.sh
```

**Вариант B: По отдельности**

Терминал 1 - API:
```bash
cd /workspaces/Test/pedro-webapp/backend
python main.py
```

Терминал 2 - Бот:
```bash
cd /workspaces/Test/pedro-webapp/backend
python bot.py
```

### 4. Создайте тестовые задания

```bash
cd /workspaces/Test/pedro-webapp/backend
python create_tasks.py
```

### 5. Настройте Web App для бота

1. Откройте @BotFather
2. `/mybots` → ваш бот
3. **Bot Settings** → **Menu Button** → **Configure Menu Button**
4. Отправьте ссылку на ваш Web App

**Для локальной разработки используйте ngrok:**

Терминал 3:
```bash
ngrok http 5173
```

Скопируйте HTTPS ссылку из ngrok и отправьте @BotFather.

### 6. Протестируйте

1. Откройте вашего бота в Telegram
2. Нажмите `/start`
3. Нажмите кнопку "🎮 Открыть приложение"
4. Выполняйте задания!

## 📁 Структура проекта

```
/workspaces/Test/pedro-webapp/
├── backend/
│   ├── main.py           # ✅ API сервер (FastAPI)
│   ├── bot.py            # ✅ Telegram бот
│   ├── ton_client.py     # ✅ TON клиент для PEDRO
│   ├── create_tasks.py   # ✅ Скрипт создания заданий
│   ├── requirements.txt  # ✅ Зависимости
│   └── .env              # ⚠️ Нужно настроить
├── frontend/
│   └── index.html        # ✅ Web App интерфейс
├── start.sh              # ✅ Скрипт запуска
└── README.md             # ✅ Документация
```

## 🔧 Проверка работы

### Проверка API
```bash
curl http://localhost:8000/
```

Должно вернуть:
```json
{
  "message": "PEDRO Token Rewards API",
  "status": "running",
  "token_contract": "EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI"
}
```

### Проверка информации о токене
```bash
curl http://localhost:8000/api/token/info
```

## ⚠️ Важно

1. **Для продакшена:**
   - Настройте HTTPS
   - Используйте PostgreSQL вместо SQLite
   - Добавьте валидацию Telegram initData
   - Реализуйте реальную отправку PEDRO через TON

2. **Безопасность:**
   - Не коммитьте `.env` в git
   - Храните приватные ключи в секрете
   - Используйте переменные окружения

3. **TON интеграция:**
   - Для отправки токенов нужен приватный ключ кошелька
   - Реализуйте через `ton_client.py` метод `transfer_tokens`

## 🆘 Если что-то не работает

1. Проверьте логи сервера
2. Убедитесь что `.env` настроен правильно
3. Проверьте подключение к Telegram API
4. Убедитесь что порты 8000 и 5173 свободны

## 📞 Поддержка

- Документация: `README.md`
- TON документация: https://docs.ton.org
- Telegram Bot API: https://core.telegram.org/bots/api

---

**PEDRO Token Contract:** `EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI`
