# 🚀 Инструкция по деплою PEDRO Token Rewards

## 📋 Требования

- Сервер с Ubuntu 20.04+ или Debian 11+
- Python 3.8+
- PostgreSQL (опционально, можно SQLite для начала)
- Nginx
- SSL сертификат (Let's Encrypt)

---

## 1️⃣ Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python и зависимостей
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y nginx
sudo apt install -y certbot python3-certbot-nginx

# Установка PostgreSQL (опционально)
sudo apt install -y postgresql postgresql-contrib
```

---

## 2️⃣ Клонирование проекта

```bash
cd /var/www
sudo git clone https://github.com/yourusername/pedro-webapp.git
sudo chown -R $USER:$USER pedro-webapp
cd pedro-webapp
```

---

## 3️⃣ Настройка окружения

```bash
# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r backend/requirements.txt

# Копирование .env
cp backend/.env.example backend/.env
nano backend/.env
```

**Заполните `.env`:**
```env
TELEGRAM_BOT_TOKEN=your_bot_token
WEB_APP_URL=https://your-domain.com
TON_NETWORK=mainnet
PEDRO_TOKEN_CONTRACT_ADDRESS=EQBIFQLb4e_NSxq86Hzr2Vtf1MTngYAETX1ia5STO2khnjhI
DATABASE_URL=./pedro.db
SECRET_KEY=your_secret_key
ADMIN_TELEGRAM_ID=your_id

# Для реальной отправки токенов:
TON_WALLET_MNEMONIC=your_wallet_mnemonic
TON_WALLET_ADDRESS=your_wallet_address
```

---

## 4️⃣ Настройка systemd сервисов

### API сервис

```bash
sudo nano /etc/systemd/system/pedro-api.service
```

**Содержимое:**
```ini
[Unit]
Description=PEDRO Token API
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/pedro-webapp/backend
ExecStart=/var/www/pedro-webapp/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### Bot сервис

```bash
sudo nano /etc/systemd/system/pedro-bot.service
```

**Содержимое:**
```ini
[Unit]
Description=PEDRO Token Telegram Bot
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/pedro-webapp/backend
ExecStart=/var/www/pedro-webapp/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### Запуск сервисов

```bash
sudo systemctl daemon-reload
sudo systemctl enable pedro-api pedro-bot
sudo systemctl start pedro-api pedro-bot
sudo systemctl status pedro-api pedro-bot
```

---

## 5️⃣ Настройка Nginx

```bash
sudo nano /etc/nginx/sites-available/pedro-webapp
```

**Конфигурация:**
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/pedro-webapp/frontend;
    }
}
```

**Активация:**
```bash
sudo ln -s /etc/nginx/sites-available/pedro-webapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 6️⃣ Настройка SSL (HTTPS)

```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

**Автоматическое обновление сертификата:**
```bash
sudo certbot renew --dry-run
```

---

## 7️⃣ Настройка базы данных (PostgreSQL - опционально)

```bash
sudo -u postgres psql

CREATE DATABASE pedro_db;
CREATE USER pedro_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE pedro_db TO pedro_user;
\q
```

**Обновите `.env`:**
```env
DATABASE_URL=postgresql://pedro_user:your_password@localhost/pedro_db
```

---

## 8️⃣ Мониторинг и логи

```bash
# Просмотр логов API
sudo journalctl -u pedro-api -f

# Просмотр логов бота
sudo journalctl -u pedro-bot -f

# Логи Nginx
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## 9️⃣ Обновление проекта

```bash
cd /var/www/pedro-webapp
git pull
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart pedro-api pedro-bot
```

---

## 🔐 Безопасность

```bash
# Настройка фаервола
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable

# Ограничение доступа к портам
sudo ufw deny 8000  # API только через Nginx
```

---

## 📊 Проверка работы

```bash
# Проверка API
curl https://your-domain.com/api/token/info

# Проверка сервисов
sudo systemctl status pedro-api
sudo systemctl status pedro-bot

# Проверка Nginx
sudo systemctl status nginx
```

---

## 🆘 Troubleshooting

**API не запускается:**
```bash
sudo journalctl -u pedro-api -n 50
```

**Бот не отвечает:**
```bash
sudo journalctl -u pedro-bot -n 50
```

**Ошибка 502 Bad Gateway:**
```bash
sudo systemctl restart pedro-api
sudo systemctl restart nginx
```

---

## 💰 Оптимизация затрат

Для экономии можно использовать:

- **VPS от $5/мес:** DigitalOcean, Linode, Vultr
- **Бесплатный SSL:** Let's Encrypt
- **Бесплатная БД:** SQLite (встроена)

---

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи через `journalctl`
2. Убедитесь что порты открыты
3. Проверьте `.env` файл
4. Перезапустите сервисы

---

**Готово! Ваш PEDRO Token Rewards работает на сервере! 🎉**
