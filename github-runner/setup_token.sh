#!/bin/bash
echo "🔑 Настройка GitHub Token"
echo "========================"
echo ""
echo "Введите ваш GitHub токен (начинается с ghp_):"
read -s TOKEN
echo ""

if [[ $TOKEN == ghp_* ]]; then
    echo "GITHUB_TOKEN=$TOKEN" > /workspaces/Test/github-runner/backend/.env
    echo "✅ Токен сохранён!"
    
    # Перезапуск backend
    echo "🔄 Перезапуск backend..."
    pkill -f "node server.js" 2>/dev/null
    sleep 2
    cd /workspaces/Test/github-runner/backend && node server.js &
    sleep 3
    echo "✅ Готово!"
    echo ""
    echo "Теперь обновите страницу и нажмите 📄 README"
else
    echo "❌ Неверный формат токена (должен начинаться с ghp_)"
fi
