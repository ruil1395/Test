# 📚 Документация для GitHub Runner

## ✅ Реализованные функции

### 1. Загрузка README из GitHub
- ✅ Загрузка README.md
- ✅ Исправление путей к изображениям
- ✅ Markdown → HTML конвертация
- ✅ Перевод заголовков на русский

### 2. Поиск альтернативной документации
- ✅ Endpoint: `/api/projects/:id/docs`
- ✅ Ищет файлы: README.md, README.ru.md, docs/README.md, INSTALL.md, USAGE.md и др.
- ✅ Автоматический поиск в дереве файлов

### 3. Перевод на русский
- ✅ 40+ заголовков переводятся автоматически
- ✅ Installation → Установка
- ✅ Usage → Использование
- ✅ Features → Возможности
- ✅ И т.д.

## 🎯 Как использовать

### Через приложение
1. Откройте проект
2. Нажмите "📄 README"
3. README загрузится с GitHub

### Через API
```bash
# Основной README
curl http://localhost:3001/api/projects/ID/readme

# Альтернативная документация
curl http://localhost:3001/api/projects/ID/docs
```

## 📁 Созданные файлы

### Сгенерированные README (64 файла)
Папка: `/workspaces/Test/github-runner/generated_readmes/`
- Все на русском языке
- С примерами использования
- С ссылками на GitHub

### Найденная документация
Папка: `/workspaces/Test/github-runner/found_docs/` (если запускали doc_finder.py)

## 🔧 Настройки

### GitHub токен
Файл: `/workspaces/Test/github-runner/backend/.env`
```env
GITHUB_TOKEN=ваш_токен
```

Без токена: 60 запросов/час
С токеном: 5000 запросов/час

## 📊 Статистика

| Метрика | Значение |
|---------|----------|
| Проектов | 64 |
| С README | ~90% |
| С переводом | 100% заголовков |
| С изображениями | ✅ Работают |

## 🚀 Команды

```bash
# Перезапуск backend
pkill -f "node server.js"
cd /workspaces/Test/github-runner/backend
node server.js &

# Генерация README
cd /workspaces/Test/github-runner/backend
python3 readme_generator.py

# Поиск документации
python3 doc_finder.py
```

---

**Все функции работают!** 🎉
