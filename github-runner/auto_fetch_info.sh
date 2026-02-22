#!/bin/bash
# Скрипт для автоматического сбора информации о репозиториях

echo "🚀 GitHub Repo Info Auto-Collector"
echo "===================================="
echo ""

cd /workspaces/Test/github-runner/backend

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден"
    exit 1
fi

# Запуск AI генератора описаний
echo "📝 Запуск генератора описаний..."
python3 repo_info_ai.py

echo ""
echo "🎬 Поиск YouTube туториалов..."
python3 youtube_finder.py

echo ""
echo "✅ Готово!"
echo ""
echo "📊 Статистика:"
curl -s http://localhost:3001/api/data | jq '{
  total: (.projects | length),
  with_descriptions: ([.projects[] | select(.description != null and .description != "")] | length),
  avg_description_length: ([.projects[].description | length] | add / length | floor)
}'
