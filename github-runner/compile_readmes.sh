#!/bin/bash
# README Compiler - Запуск компиляции README для проектов без документации

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
CLONED_DIR="$SCRIPT_DIR/cloned_projects"
DATA_DIR="$SCRIPT_DIR/data"
OUTPUT_DIR="$SCRIPT_DIR/generated_readmes"

echo "🔧 README Compiler"
echo "=================="
echo "Клонированные проекты: $CLONED_DIR"
echo "Данные: $DATA_DIR"
echo "Выход: $OUTPUT_DIR"
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден"
    exit 1
fi

# Создание выходной директории
mkdir -p "$OUTPUT_DIR"

# Запуск компилятора
cd "$BACKEND_DIR"
python3 readme_compiler.py

echo ""
echo "✅ Готово!"
echo "📁 Скомпилированные README: $OUTPUT_DIR/compiled_readmes/"
echo "📊 Метаданные: $OUTPUT_DIR/compiled_readmes_meta.json"
