#!/bin/bash
# Скрипт для быстрого деплоя PEDRO Token Rewards на сервер

set -e

echo "🚀 PEDRO Token Rewards - Деплой на сервер"
echo "=========================================="

# Проверка что скрипт запущен от root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Запустите скрипт от root (sudo ./deploy.sh)"
    exit 1
fi

# Цвета
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Функция для печати статуса
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Установка зависимостей
echo ""
print_info "Установка зависимостей..."
apt update
apt install -y python3 python3-pip python3-venv nginx git curl

print_status "Зависимости установлены"

# Создание директории
echo ""
print_info "Создание директории проекта..."
mkdir -p /var/www/pedro-webapp
cd /var/www/pedro-webapp

# Клонирование репозитория (если есть)
if [ -d ".git" ]; then
    print_info "Обновление репозитория..."
    git pull
else
    print_info "Клонируйте ваш репозиторий:"
    echo "   git clone https://github.com/yourusername/pedro-webapp.git ."
    read -p "Нажмите Enter для продолжения без клонирования..."
fi

# Создание виртуального окружения
echo ""
print_info "Настройка Python окружения..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt

print_status "Python окружение настроено"

# Создание .env файла
if [ ! -f "backend/.env" ]; then
    echo ""
    print_info "Создание .env файла..."
    cp backend/.env.example backend/.env
    print_error "Отредактируйте backend/.env и заполните переменные!"
    echo "   nano backend/.env"
    read -p "Нажмите Enter после редактирования..."
    nano backend/.env
fi

# Создание systemd сервисов
echo ""
print_info "Создание systemd сервисов..."

cat > /etc/systemd/system/pedro-api.service << EOF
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
EOF

cat > /etc/systemd/system/pedro-bot.service << EOF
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
EOF

systemctl daemon-reload
systemctl enable pedro-api pedro-bot

print_status "Сервисы созданы"

# Настройка Nginx
echo ""
print_info "Настройка Nginx..."

read -p "Введите ваш домен (или нажмите Enter для localhost): " DOMAIN
DOMAIN=${DOMAIN:-"localhost"}

cat > /etc/nginx/sites-available/pedro-webapp << EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /static {
        alias /var/www/pedro-webapp/frontend;
    }
}
EOF

ln -sf /etc/nginx/sites-available/pedro-webapp /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx

print_status "Nginx настроен"

# Настройка SSL
echo ""
read -p "Настроить SSL сертификат? (y/n): " SETUP_SSL

if [ "$SETUP_SSL" = "y" ]; then
    apt install -y certbot python3-certbot-nginx
    certbot --nginx -d $DOMAIN -d www.$DOMAIN
    print_status "SSL настроен"
fi

# Запуск сервисов
echo ""
print_info "Запуск сервисов..."
systemctl start pedro-api pedro-bot
systemctl status pedro-api pedro-bot --no-pager

print_status "Сервисы запущены"

# Финальная проверка
echo ""
echo "=========================================="
print_status "Деплой завершен!"
echo ""
echo "📊 Статус сервисов:"
echo "   sudo systemctl status pedro-api"
echo "   sudo systemctl status pedro-bot"
echo ""
echo "📄 Логи:"
echo "   sudo journalctl -u pedro-api -f"
echo "   sudo journalctl -u pedro-bot -f"
echo ""
echo "🌐 Web App:"
if [ "$DOMAIN" = "localhost" ]; then
    echo "   http://localhost"
else
    echo "   https://$DOMAIN"
fi
echo ""
echo "🔧 Обновление проекта:"
echo "   cd /var/www/pedro-webapp"
echo "   git pull"
echo "   sudo systemctl restart pedro-api pedro-bot"
echo ""
echo "=========================================="
