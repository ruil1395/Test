# 🚀 PEDRO Token Rewards - Шпаргалка для продолжения

**Файл для быстрой справки** | Версия: 1.0 | Дата: 20.02.2026

---

## 📁 Где что находится:

```
/workspaces/Test/pedro-webapp/

📋 PROJECT_HISTORY.md    ← Полная история (читай это!)
📖 README.md             ← Основная документация
⚡ QUICKSTART.md         ← Быстрый старт

🔧 backend/
   main.py               ← API сервер (1653 строки)
   bot.py                ← Telegram бот
   app.py                ← Web App сервер
   admin.html            ← Админ панель
   .env                  ← Конфигурация (тут ключи!)

🎨 frontend/
   index.html            ← Web App интерфейс
```

---

## 🔑 Ключевые файлы для продолжения:

### 1. Для подключения платежей:
```
backend/cis_payment_gateway.py  ← Шлюз для СНГ
backend/payment_gateway.py      ← Глобальный шлюз
backend/.env                    ← Добавь API ключи сюда
```

### 2. Для TON интеграции:
```
backend/ton_client.py     ← TON блокчейн клиент
backend/withdrawal.py     ← Вывод токенов
```

### 3. Для админки:
```
backend/admin.html        ← Админ панель
backend/main.py           ← API эндпоинты для админки
```

---

## 🎯 Что уже работает:

| Функция | Статус | Файл |
|---------|--------|------|
| Web App | ✅ | frontend/index.html |
| Задания | ✅ | backend/main.py |
| Рефералы | ✅ | backend/referral_system.py |
| Донаты | ✅ | backend/main.py |
| TON Direct | ✅ | backend/payment_gateway.py |
| Админка | ✅ | backend/admin.html |
| Блокировки | ✅ | backend/main.py |

---

## ⏳ Что требует API ключей:

| Провайдер | Что нужно | Где взять |
|-----------|-----------|-----------|
| **CryptoBot** | TOKEN | @CryptoBot → /pay |
| **Cryptomus** | UUID + API_KEY | cryptomus.com |
| **AAIO** | MERCHANT_ID + KEY_1 + KEY_2 | aaio.so |
| **Payok** | API_ID + KEY | payok.io |
| **YooKassa** | SHOP_ID + SECRET_KEY | yookassa.ru |

---

## 🚀 Быстрый старт:

```bash
# Перейти в проект
cd /workspaces/Test/pedro-webapp

# Запустить API
cd backend && python main.py &

# Запустить Web App
python app.py &

# Запустить бота
python bot.py &
```

---

## 📡 API для продолжения:

### Подключить CryptoBot:
```python
# backend/cis_payment_gateway.py
# Метод: create_cryptobot_invoice()
# Нужно: CRYPTOBOT_TOKEN в .env
```

### Подключить Cryptomus:
```python
# backend/cis_payment_gateway.py
# Метод: create_cryptomus_payment()
# Нужно: CRYPTOMUS_UUID + CRYPTOMUS_API_KEY
```

### Подключить AAIO:
```python
# backend/cis_payment_gateway.py
# Метод: create_aaio_payment()
# Нужно: AAIO_MERCHANT_ID + AAIO_KEY_1
```

---

## 🔧 Конфигурация (.env):

```env
# Обязательно:
TELEGRAM_BOT_TOKEN=xxx
WEB_APP_URL=https://xxx.app.github.dev
ADMIN_TELEGRAM_ID=441292958

# TON (для отправки токенов):
TON_WALLET_ADDRESS=EQ...
TON_WALLET_MNEMONIC="word1 word2..."

# Платежи (на будущее):
CRYPTOBOT_TOKEN=
CRYPTOMUS_UUID=
CRYPTOMUS_API_KEY=
AAIO_MERCHANT_ID=
```

---

## 📞 Команды для продолжения:

### "Подключи CryptoBot"
→ Нужен токен из @CryptoBot
→ Добавить в .env: CRYPTOBOT_TOKEN=xxx
→ Реализовать в cis_payment_gateway.py

### "Настрой TON кошелек"
→ Нужна мнемоника от TonKeeper
→ Добавить в .env: TON_WALLET_MNEMONIC="..."
→ Установить: pip install pytoniq

### "Задеплой на сервер"
→ Читать: DEPLOYMENT.md
→ Или выполнить: ./deploy.sh

---

## 📚 Документация по темам:

| Тема | Файл |
|------|------|
| Деплой | DEPLOYMENT.md |
| Админка | ADMIN_SECURITY.md |
| TON кошелек | TON_WALLET_SETUP.md |
| Донаты | DONATION_SYSTEM.md |
| Платежи | PAYMENT_SETUP.md, CIS_PAYMENT_GUIDE.md |
| Полная история | PROJECT_HISTORY.md |

---

## 🎯 Приоритеты для продолжения:

### 1️⃣ Первой очереди:
- [ ] Получить API ключ CryptoBot
- [ ] Реализовать CryptoBot интеграцию
- [ ] Протестировать на малых суммах

### 2️⃣ Второй очереди:
- [ ] Получить Cryptomus API
- [ ] Подключить Cryptomus
- [ ] Настроить TON_WALLET_MNEMONIC

### 3️⃣ Третьей очереди:
- [ ] Получить AAIO ключи
- [ ] Подключить карты РФ/СНГ
- [ ] Задеплоить на сервер

---

## 💡 Примеры запросов для продолжения:

```
"Подключи CryptoBot, вот токен: xxx"
"Настрой TON кошелек для отправки токенов"
"Добавь верификацию транзакций в блокчейне"
"Задеплой на DigitalOcean"
"Добавь уведомления в Telegram"
```

---

## 📊 Статус проекта:

```
✅ MVP готово (100%)
✅ Web App (100%)
✅ Админ панель (100%)
✅ TON Direct (100%)
⏳ CryptoBot (0% - нужен API ключ)
⏳ Cryptomus (0% - нужен API ключ)
⏳ AAIO (0% - нужен API ключ)
⏳ Деплой (0% - на будущее)
```

---

## 🎉 Итог:

**Проект готов к использованию!**

Для полноценных платежей нужно только:
1. Получить API ключи выбранных провайдеров
2. Добавить в `.env`
3. Реализовать вызовы API (15-30 минут на каждого)

**Вся информация для продолжения в файле PROJECT_HISTORY.md**

---

**Готов к продолжению! 🚀**
