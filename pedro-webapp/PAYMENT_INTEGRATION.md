# 💳 Интеграция платежной системы - Пошаговая инструкция

## ✅ Что уже реализовано:

### Backend (готово):
- ✅ `payment_gateway.py` - Платежный шлюз
- ✅ API эндпоинты в `main.py`:
  - `GET /api/payment/rates` - Курсы валют
  - `GET /api/payment/currencies` - Список валют
  - `POST /api/payment/create` - Создать платеж
  - `GET /api/payment/{id}` - Статус платежа
  - `POST /api/payment/{id}/confirm` - Подтвердить оплату
  - `GET /api/payment/user/{id}` - История платежей
- ✅ База данных: таблица `external_payments`

---

## 🔧 Настройка (3 шага)

### Шаг 1: Получите API ключи (опционально)

**Для крипто платежей:**
1. https://nowpayments.io → Sign Up
2. Dashboard → API Keys
3. Скопируйте API Key

**Для карт:**
1. https://stripe.com → Register
2. Developers → API Keys
3. Скопируйте Secret Key

**Или используйте режим без API** (прямые переводы):
- Просто укажите свой TON кошелек

---

### Шаг 2: Настройте .env

```bash
cd /workspaces/Test/pedro-webapp/backend
nano .env
```

**Добавьте:**
```env
# Кошелек для получения донатов
TON_WALLET_ADDRESS=EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI

# NOWPayments (крипто) - опционально
NOWPAYMENTS_API_KEY=your_api_key_here

# Stripe (карты) - опционально
STRIPE_SECRET_KEY=sk_live_xxx
```

---

### Шаг 3: Перезапустите сервер

```bash
pkill -f "python.*main.py"
cd /workspaces/Test/pedro-webapp/backend
python main.py &
```

---

## 🧪 Тестирование API

### 1. Получить курсы:

```bash
curl http://localhost:8000/api/payment/rates
```

**Ответ:**
```json
{
  "pedro_price_usd": 0.4,
  "rates": {
    "TON": 2.5,
    "USDT": 1.0,
    "BTC": 45000,
    "ETH": 2500
  },
  "conversion": {
    "TON": 0.16,
    "USDT": 0.4,
    "BTC": 0.00000889,
    "ETH": 0.00016
  }
}
```

### 2. Создать платеж:

```bash
curl -X POST http://localhost:8000/api/payment/create \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "amount_pedro": 100,
    "currency": "TON",
    "payment_type": "crypto"
  }'
```

**Ответ:**
```json
{
  "success": true,
  "payment_id": 1,
  "mode": "direct",
  "currency": "TON",
  "amount": 0.16,
  "pay_address": "EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI",
  "amount_pedro": 100,
  "instruction": "Отправьте 0.16 TON на адрес EQ..."
}
```

### 3. Подтвердить платеж:

```bash
curl -X POST http://localhost:8000/api/payment/1/confirm \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_hash": "tx_hash_here"
  }'
```

**Ответ:**
```json
{
  "success": true,
  "message": "100 PEDRO начислено!"
}
```

---

## 📱 Frontend интеграция

### Добавьте кнопку "Оплатить картой/crypto":

В `frontend/index.html` во вкладку "Донаты" добавьте:

```html
<!-- Кнопка вызова оплаты -->
<button class="btn btn-primary" onclick="openPaymentModal()" style="margin-top: 12px;">
  💳 Оплатить картой / Crypto
</button>

<!-- Модальное окно -->
<div id="payment-modal" class="modal" style="display: none;">
  <div class="modal-content">
    <div class="modal-header">
      <h3>💎 Оплата</h3>
      <button class="modal-close" onclick="closePaymentModal()">&times;</button>
    </div>
    
    <div class="form-group">
      <label>Сумма (PEDRO):</label>
      <input type="number" id="payment-amount" class="wallet-input" value="100">
    </div>
    
    <div class="form-group">
      <label>Способ оплаты:</label>
      <select id="payment-type" class="wallet-input">
        <option value="crypto">💎 Криптовалюта</option>
        <option value="card">💳 Банковская карта</option>
      </select>
    </div>
    
    <div class="form-group" id="crypto-currency-group">
      <label>Криптовалюта:</label>
      <select id="payment-currency" class="wallet-input">
        <option value="TON">💎 TON</option>
        <option value="USDT">💵 USDT</option>
        <option value="BTC">₿ Bitcoin</option>
        <option value="ETH">Ξ Ethereum</option>
      </select>
    </div>
    
    <button class="btn btn-success" onclick="createPayment()">Создать платеж</button>
    
    <div id="payment-result" style="display: none; margin-top: 16px; padding: 16px; background: #f5f5f5; border-radius: 12px;">
      <h4>📤 Инструкция:</h4>
      <p id="payment-instruction-text" style="font-size: 14px; margin: 12px 0;"></p>
      <div style="display: flex; gap: 8px; margin-top: 12px;">
        <button class="btn btn-primary btn-small" onclick="copyAddress()">📋 Копировать</button>
        <button class="btn btn-success btn-small" onclick="confirmPayment()">✅ Я оплатил</button>
      </div>
    </div>
  </div>
</div>
```

### JavaScript функции:

```javascript
let currentPaymentId = null;

function openPaymentModal() {
  document.getElementById('payment-modal').style.display = 'flex';
}

function closePaymentModal() {
  document.getElementById('payment-modal').style.display = 'none';
  document.getElementById('payment-result').style.display = 'none';
}

async function createPayment() {
  const amount = parseFloat(document.getElementById('payment-amount').value);
  const paymentType = document.getElementById('payment-type').value;
  const currency = document.getElementById('payment-currency').value;
  
  try {
    const response = await fetch(`${API_URL}/payment/create`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: user.id,
        amount_pedro: amount,
        currency: currency,
        payment_type: paymentType
      })
    });
    
    if (response.ok) {
      const result = await response.json();
      currentPaymentId = result.payment_id;
      
      // Показать инструкцию
      document.getElementById('payment-instruction-text').innerHTML = `
        <strong>Отправьте:</strong> ${result.amount} ${result.currency}<br>
        <strong>На адрес:</strong> <code>${result.pay_address}</code><br>
        <strong>Вы получите:</strong> ${amount} PEDRO
      `;
      document.getElementById('payment-result').style.display = 'block';
    } else {
      throw new Error('Ошибка создания платежа');
    }
  } catch (e) {
    alert('Ошибка: ' + e.message);
  }
}

function copyAddress() {
  const address = document.getElementById('payment-instruction-text').querySelector('code').textContent;
  navigator.clipboard.writeText(address);
  alert('Адрес скопирован!');
}

async function confirmPayment() {
  if (!currentPaymentId) return;
  
  const txHash = prompt('Введите хэш транзакции (опционально):');
  
  try {
    const response = await fetch(`${API_URL}/payment/${currentPaymentId}/confirm`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        transaction_hash: txHash || null
      })
    });
    
    if (response.ok) {
      const result = await response.json();
      alert(result.message);
      closePaymentModal();
      
      // Обновить баланс
      location.reload();
    } else {
      throw new Error('Ошибка подтверждения');
    }
  } catch (e) {
    alert('Ошибка: ' + e.message);
  }
}
```

---

## 📊 Админ панель

Добавьте вкладку "Платежи" в админ панель:

```html
<button class="tab" onclick="showTab('payments')">💳 Платежи</button>

<div id="payments-tab" class="tab-content">
  <h2>Внешние платежи</h2>
  <table>
    <thead>
      <tr>
        <th>ID</th>
        <th>User</th>
        <th>Сумма</th>
        <th>Валюта</th>
        <th>Статус</th>
        <th>Действия</th>
      </tr>
    </thead>
    <tbody id="payments-table"></tbody>
  </table>
</div>
```

```javascript
async function loadPayments() {
  const payments = await fetch(`${API_URL}/admin/payments`).then(r => r.json());
  const tbody = document.getElementById('payments-table');
  
  tbody.innerHTML = payments.map(p => `
    <tr>
      <td>${p.id}</td>
      <td>User #${p.user_id}</td>
      <td>${p.amount_requested} PEDRO</td>
      <td>${p.currency}</td>
      <td>${p.status}</td>
      <td>
        ${p.status === 'pending' ? `
          <button class="btn btn-success btn-small" onclick="approvePayment(${p.id})">✓</button>
        ` : '-'}
      </td>
    </tr>
  `).join('');
}

async function approvePayment(id) {
  if (!confirm('Одобрить платеж?')) return;
  
  await fetch(`${API_URL}/admin/payment/${id}/approve`, { method: 'POST' });
  alert('Платеж одобрен!');
  loadPayments();
}
```

---

## ✅ Финальная проверка

1. **Проверьте API:**
   ```bash
   curl http://localhost:8000/api/payment/rates
   ```

2. **Создайте тестовый платеж:**
   ```bash
   curl -X POST http://localhost:8000/api/payment/create \
     -H "Content-Type: application/json" \
     -d '{"user_id": 1, "amount_pedro": 100, "currency": "TON", "payment_type": "crypto"}'
   ```

3. **Подтвердите платеж:**
   ```bash
   curl -X POST http://localhost:8000/api/payment/1/confirm \
     -H "Content-Type: application/json" \
     -d '{"transaction_hash": "test"}'
   ```

---

## 🎉 Готово!

Система принимает донаты в:
- 💎 TON, USDT, BTC, ETH
- 💳 Visa, Mastercard (через API)

**Документация:** `PAYMENT_SETUP.md`

**Следующий шаг:** Добавить frontend интерфейс для оплаты.
