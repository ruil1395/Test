# 💳 Настройка приема донатов (Crypto + Карты)

## 📋 Поддерживаемые способы оплаты

### Криптовалюты:
- 💎 **TON** (The Open Network)
- 💵 **USDT** (Tether TRC20/ERC20)
- ₿ **BTC** (Bitcoin)
- Ξ **ETH** (Ethereum)

### Карты:
- 💳 Visa
- 💳 Mastercard
- 💳 MIR (через криптошлюзы)

### Платежные системы:
- 📱 Apple Pay
- 📱 Google Pay

---

## 🔧 Варианты интеграции

### Вариант 1: NOWPayments (Рекомендуется)

**Что это:** Крипто платежный шлюз
**Валюты:** TON, USDT, BTC, ETH, 100+ других
**Комиссия:** 0.5-1%
**Карты:** Да (через crypto-to-fiat)

**Настройка:**

1. **Зарегистрируйтесь:** https://nowpayments.io
2. **Получите API ключ:** Dashboard → API Keys
3. **Добавьте в .env:**
   ```env
   NOWPAYMENTS_API_KEY=your_api_key_here
   ```

**Преимущества:**
- ✅ Автоматическая конвертация
- ✅ Поддержка многих валют
- ✅ Низкие комиссии
- ✅ Автоматические выплаты

---

### Вариант 2: Stripe (Карты)

**Что это:** Платежный процессор для карт
**Валюты:** USD, EUR, GBP и др.
**Комиссия:** 2.9% + $0.30
**Карты:** Visa, Mastercard, Amex

**Настройка:**

1. **Зарегистрируйтесь:** https://stripe.com
2. **Получите ключи:** Dashboard → Developers → API Keys
3. **Добавьте в .env:**
   ```env
   STRIPE_SECRET_KEY=sk_live_...
   ```

**Ограничения:**
- ⚠️ Требуется верификация бизнеса
- ⚠️ Не работает с РФ картами

---

### Вариант 3: TON Connect (Прямые переводы)

**Что это:** Прямые переводы в TON
**Валюты:** TON, Jetton токены (включая PEDRO)
**Комиссия:** ~0.05 TON за транзакцию

**Настройка:**

1. **Установите TON кошелек** (TonKeeper)
2. **Получите адрес кошелька**
3. **Добавьте в .env:**
   ```env
   TON_WALLET_ADDRESS=EQ...
   ```

**Преимущества:**
- ✅ Минимальные комиссии
- ✅ Мгновенные переводы
- ✅ Прямая интеграция с Telegram

---

## 🚀 Быстрый старт (без API ключей)

Система работает **без API ключей** в режиме "прямых переводов":

### 1. Настройте кошелек для получения:

```env
TON_WALLET_ADDRESS=EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI
```

### 2. Пользователь видит инструкцию:

```
💎 Для оплаты отправьте:
   0.4 TON на адрес:
   EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI
   
   После подтверждения вы получите 100 PEDRO
```

### 3. Админ проверяет поступление:

```bash
# В админ панели: Платежи → Проверить
# Или через TON explorer
```

---

## 📊 Как это работает

### Crypto платеж (TON/USDT/BTC/ETH):

```
1. Пользователь выбирает сумму в PEDRO
   ↓
2. Конвертация в криптовалюту по курсу
   ↓
3. Генерация адреса для оплаты
   ↓
4. Пользователь отправляет crypto
   ↓
5. Система проверяет транзакцию
   ↓
6. Начисление PEDRO пользователю ✅
```

### Платеж картой:

```
1. Пользователь выбирает сумму в PEDRO
   ↓
2. Конвертация в USD/EUR
   ↓
3. Генерация Stripe payment link
   ↓
4. Пользователь оплачивает картой
   ↓
5. Stripe подтверждает оплату
   ↓
6. Начисление PEDRO пользователю ✅
```

---

## 💱 Курсы валют

Система автоматически получает курсы через CoinGecko API:

```python
TON:  $2.5  → 1 PEDRO = 0.4 TON
USDT: $1.0  → 1 PEDRO = 1 USDT
BTC:  $45K  → 1 PEDRO = 0.000009 BTC
ETH:  $2.5K → 1 PEDRO = 0.00016 ETH
```

**Формула:** `1 PEDRO = $0.4 USD` (настраивается)

---

## 🔧 API Endpoints

### Создание платежа:

```bash
POST /api/payment/create
{
  "user_id": 1,
  "amount_pedro": 100,
  "currency": "TON",      # TON, USDT, BTC, ETH, USD, EUR
  "payment_type": "crypto" # crypto или card
}
```

**Ответ:**
```json
{
  "success": true,
  "payment_id": "pay_123",
  "pay_address": "EQ...",
  "amount": 0.4,
  "currency": "TON",
  "expires_at": "2024-02-20T17:00:00Z"
}
```

### Проверка статуса:

```bash
GET /api/payment/status/pay_123
```

**Ответ:**
```json
{
  "status": "completed",
  "amount_received": 0.4,
  "transaction_hash": "tx_hash_..."
}
```

---

## 📱 Интерфейс оплаты

```
┌─────────────────────────────────────┐
│  💎 Сделать донат                   │
│                                     │
│  Сумма: [100] PEDRO                │
│                                     │
│  Способ оплаты:                     │
│  ┌─────────────────────────────┐   │
│  │ 💎 TON (0.4 TON)           │   │
│  │ 💵 USDT (1 USDT)           │   │
│  │ ₿ BTC (0.000009 BTC)       │   │
│  │ Ξ ETH (0.00016 ETH)        │   │
│  │ 💳 Карта ($1 USD)          │   │
│  └─────────────────────────────┘   │
│                                     │
│  [Оплатить]                         │
└─────────────────────────────────────┘

После выбора TON:
┌─────────────────────────────────────┐
│  📤 Оплата через TON                │
│                                     │
│  Отправьте: 0.4 TON                │
│  На адрес:                          │
│  EQBIFQLb4e_NSxq86Hzr2Vtf1MTng...  │
│                                     │
│  [Копировать адрес]                 │
│                                     │
│  ⏳ Ожидание оплаты...              │
└─────────────────────────────────────┘
```

---

## ⚙️ Настройка для продакшена

### 1. Получите API ключи:

- [NOWPayments](https://nowpayments.io) → API Key
- [Stripe](https://stripe.com) → Secret Key
- [CoinGecko](https://coingecko.com) → API Key (опционально)

### 2. Настройте .env:

```env
# Кошелек для получения
TON_WALLET_ADDRESS=EQ...
TON_WALLET_MNEMONIC="word1 word2 ... word24"

# NOWPayments (crypto)
NOWPAYMENTS_API_KEY=xxx

# Stripe (карты)
STRIPE_SECRET_KEY=sk_live_xxx

# Курсы (опционально)
COINGECKO_API_KEY=xxx
```

### 3. Обновите курсы PEDRO:

В `payment_gateway.py` измените:
```python
amount_usd = amount_pedro * 0.4  # Ваш курс PEDRO к USD
```

### 4. Настройте webhook для авто-подтверждения:

```python
@app.post("/api/payment/webhook")
async def payment_webhook(request: Request):
    # Обработка уведомлений от NOWPayments/Stripe
    pass
```

---

## 🧪 Тестирование

### 1. Проверка курсов:

```bash
curl http://localhost:8000/api/payment/rates
```

### 2. Создание тестового платежа:

```bash
curl -X POST http://localhost:8000/api/payment/create \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "amount_pedro": 100, "currency": "TON", "payment_type": "crypto"}'
```

### 3. Проверка статуса:

```bash
curl http://localhost:8000/api/payment/status/pay_123
```

---

## 📁 Файлы

```
backend/
├── payment_gateway.py     # Платежный шлюз
├── main.py                # API эндпоинты
├── migrate_add_payments.py # Миграция БД
└── .env                   # Конфигурация
```

---

## ✅ Чеклист готовности

- [ ] Настроен TON кошелек
- [ ] Получен API ключ NOWPayments (опционально)
- [ ] Получен API ключ Stripe (опционально)
- [ ] Заполнен .env
- [ ] Запущена миграция БД
- [ ] Протестирован тестовый платеж
- [ ] Настроен webhook для авто-подтверждения

---

**Готово! Система принимает донаты в crypto и картах! 🚀**
