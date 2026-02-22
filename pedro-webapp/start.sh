#!/bin/bash
# Скрипт быстрого запуска PEDRO Token Rewards

echo "🚀 PEDRO Token Rewards - Запуск..."

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python 3.8+"
    exit 1
fi

# Переход в директорию backend
cd "$(dirname "$0")/backend"

# Установка зависимостей
echo "📦 Установка зависимостей..."
pip install -r requirements.txt

# Проверка .env файла
if [ ! -f .env ]; then
    echo "⚠️  Файл .env не найден. Копируем из .env.example..."
    cp .env.example .env
    echo "📝 Отредактируйте .env и добавьте ваш TELEGRAM_BOT_TOKEN"
    exit 0
fi

# Запуск сервера
echo "🔧 Запуск API сервера на порту 8000..."
python main.py &
API_PID=$!

# Запуск бота
echo "🤖 Запуск Telegram бота..."
python bot.py &
BOT_PID=$!

echo ""
echo "✅ Сервисы запущены!"
echo "   API: http://localhost:8000"
echo "   Frontend: откройте frontend/index.html в браузере"
echo ""
echo "Для остановки нажмите Ctrl+C"

# Обработка остановки
trap "kill $API_PID $BOT_PID 2>/dev/null; echo '👋 Остановлено'; exit" INT TERM

# Ожидание
wait
