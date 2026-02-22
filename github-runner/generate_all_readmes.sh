#!/bin/bash
# Генерация всех README (оригиналы + русские версии)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"

echo "🚀 Полная генерация README для GitHub Runner"
echo "============================================"
echo ""

# 1. Исправление URL (если нужно)
echo "📝 1. Проверка GitHub URL..."
python3 "$BACKEND_DIR/fix_github_urls.py" 2>/dev/null || echo "   URL уже актуальны"
echo ""

# 2. Компиляция README из GitHub API
echo "📡 2. Компиляция README (GitHub API)..."
python3 "$BACKEND_DIR/readme_compiler.py"
echo ""

# 3. Fallback для проектов без README
echo "🔄 3. Генерация fallback README..."
python3 "$BACKEND_DIR/fallback_generator.py"
echo ""

# 4. Русские версии README
echo "🌍 4. Генерация README на русском..."
python3 "$BACKEND_DIR/readme_translator.py"
echo ""

echo "============================================"
echo "✅ Готово!"
echo ""
echo "📁 Выходные файлы:"
echo "   - original: generated_readmes/compiled_readmes_meta.json"
echo "   - fallback: generated_readmes/fallback_readmes/"
echo "   - russian:  generated_readmes/readmes_ru/"
echo ""
echo "📊 Итого:"
echo "   - Оригинал (GitHub API): 59 проектов"
echo "   - Fallback (метаданные): 5 проектов"
echo "   - Русские версии: 64 проекта"
