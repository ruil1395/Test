# 🔐 Настройка TON кошелька для отправки токенов

## 📋 Что нужно для работы

### 1. TON кошелек с токенами PEDRO

Для отправки токенов пользователям вам нужен:
- TON кошелек с токенами PEDRO
- Мнемоническая фраза (24 слова) от кошелька
- Небольшое количество TON для оплаты газа

---

## 🔑 Получение мнемонической фразы

### Вариант 1: TonKeeper (рекомендуется)

1. **Установите TonKeeper:**
   - iOS: [App Store](https://apps.apple.com/app/tonkeeper/id1453426393)
   - Android: [Google Play](https://play.google.com/store/apps/details?id=com.tonkeeper.ton)

2. **Создайте новый кошелек или импортируйте существующий**

3. **Сохраните мнемоническую фразу:**
   - Настройки → Безопасность → Показать секретную фразу
   - Скопируйте 24 слова

4. **Скопируйте адрес кошелька:**
   - Нажмите на адрес чтобы скопировать
   - Должен начинаться с `EQ...` или `UQ...`

---

### Вариант 2: MyTonWallet

1. Откройте https://mytonwallet.io/
2. Создайте кошелек
3. Сохраните мнемоническую фразу
4. Скопируйте адрес

---

## ⚙️ Настройка .env файла

Откройте `/workspaces/Test/pedro-webapp/backend/.env` и добавьте:

```env
# Мнемоническая фраза (24 слова через пробел)
TON_WALLET_MNEMONIC="word1 word2 word3 word4 word5 word6 word7 word8 word9 word10 word11 word12 word13 word14 word15 word16 word17 word18 word19 word20 word21 word22 word23 word24"

# Адрес вашего кошелька
TON_WALLET_ADDRESS="EQ..."

# API ключ для toncenter (опционально, для повышенных лимитов)
TONCENTER_API_KEY=""
```

---

## 📝 Пример заполнения

```env
# Telegram Bot Token
TELEGRAM_BOT_TOKEN=8512516035:AAG4uZGtNEHbinVx-UJ8M5Smd2xDFL7gEIs

# Web App URL
WEB_APP_URL=https://your-app.app.github.dev

# TON настройки
TON_NETWORK=mainnet
PEDRO_TOKEN_CONTRACT_ADDRESS=EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI

# Кошелек для отправки токенов
TON_WALLET_MNEMONIC="abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon art"
TON_WALLET_ADDRESS="EQD1234567890abcdefghijklmnopqrstuvwxyz1234567890"

# База данных
DATABASE_URL=./pedro.db

# Секретный ключ
SECRET_KEY=pedro_secret_key_2024

# Админ
ADMIN_TELEGRAM_ID=441292958
ADMIN_PIN=1234
ADMIN_2FA_CODE=7777
```

---

## ⚠️ Важные предупреждения

### Безопасность

1. **НИКОГДА не коммитьте .env в git!**
   ```bash
   # Проверьте что .env в .gitignore
   cat .gitignore | grep .env
   ```

2. **Храните мнемоническую фразу в секрете!**
   - Не передавайте третьим лицам
   - Не сохраняйте в облако
   - Используйте secure vault для production

3. **Используйте отдельный кошелек для выплат!**
   - Не храните все токены на одном кошельке
   - Переводите только необходимую сумму для выплат

---

## 🧪 Тестирование на Testnet

### 1. Получите тестовые TON

1. Откройте https://t.me/testgiver_ton_bot
2. Отправьте `/start`
3. Получите тестовые TON

### 2. Получите тестовые PEDRO

1. Найдите faucet для PEDRO в testnet
2. Или создайте свой тестовый токен

### 3. Настройте .env для testnet

```env
TON_NETWORK=testnet
TON_WALLET_MNEMONIC="your testnet mnemonic"
TON_WALLET_ADDRESS="EQ...testnet"
```

---

## 🚀 Проверка настройки

### 1. Проверьте что кошелек настроен

```bash
cd /workspaces/Test/pedro-webapp/backend
python -c "from withdrawal import PEDROWithdrawal; w = PEDROWithdrawal(); print(w.get_withdrawal_info())"
```

**Ожидаемый результат:**
```python
{
    'token': 'PEDRO',
    'wallet_configured': True,
    'wallet_address': 'EQ...',
    'ready_for_withdrawals': True
}
```

### 2. Протестируйте отправку

```bash
python -c "
import asyncio
from withdrawal import PEDROWithdrawal

async def test():
    w = PEDROWithdrawal()
    result = await w.test_transfer('UQ...test_address', 1.0)
    print(result)

asyncio.run(test())
"
```

---

## 📊 Процесс вывода после настройки

```
1. Пользователь создаёт заявку на вывод (≥100 PEDRO)
   ↓
2. Админ одобряет в админ панели
   ↓
3. Вызывается process_withdrawal()
   ↓
4. Создаётся Jetton Transfer сообщение
   ↓
5. Подписывается приватным ключом
   ↓
6. Отправляется в TON блокчейн
   ↓
7. Получаем tx_hash
   ↓
8. Обновляем статус транзакции
   ↓
9. Пользователь получает PEDRO ✅
```

---

## 🔍 Отладка

### Ошибка: "Приватный ключ не настроен"

**Решение:**
1. Проверьте что `TON_WALLET_MNEMONIC` в `.env`
2. Перезапустите сервер
3. Проверьте через `get_withdrawal_info()`

### Ошибка: "Неверная мнемоника"

**Решение:**
1. Проверьте что все 24 слова на месте
2. Проверьте порядок слов
3. Проверьте что нет лишних пробелов

### Ошибка: "Недостаточно средств"

**Решение:**
1. Проверьте баланс PEDRO на кошельке
2. Проверьте что есть TON для оплаты газа (~0.05 TON на транзакцию)

---

## 📞 Поддержка

При проблемах:
1. Проверьте логи: `tail -f /tmp/api.log`
2. Проверьте `.env` файл
3. Протестируйте на testnet сначала
4. Убедитесь что у кошелька есть PEDRO и TON

---

## ✅ Чеклист готовности

- [ ] Получена мнемоническая фраза
- [ ] Скопирован адрес кошелька
- [ ] Заполнен `.env` (TON_WALLET_MNEMONIC, TON_WALLET_ADDRESS)
- [ ] Установлены библиотеки (`pip install -r requirements.txt`)
- [ ] Проверено через `get_withdrawal_info()`
- [ ] Есть баланс PEDRO на кошельке
- [ ] Есть TON для газа
- [ ] Протестировано на небольшой сумме

---

**Готово! Теперь приложение может отправлять токены PEDRO пользователям! 🚀**
