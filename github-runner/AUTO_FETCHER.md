# 🤖 Auto Info Fetcher

Автоматический сбор информации о GitHub репозиториях.

## 📁 Скрипты

### 1. `repo_info_ai.py`
**Назначение:** Авто-генерация описаний на русском языке

**Что делает:**
- Получает информацию из GitHub API
- Скачивает README файл
- Анализирует содержимое (примеры кода, ключевые слова)
- Генерирует описание на русском по шаблону

**Пример описания:**
```
🔍 Сканер для OSINT расследований. Python, быстрый, CLI. Пример: `python sherlock.py user123`. Для поиска и анализа данных.
```

**Использование:**
```bash
cd backend
python3 repo_info_ai.py
```

**Настройка:**
Для обхода GitHub rate limit добавьте токен:
```python
GITHUB_TOKEN = 'ghp_your_token_here'
```

---

### 2. `resources_finder.py`
**Назначение:** Генерация ссылок на туториалы и документацию

**Что делает:**
- Генерирует ссылки на YouTube поиск для каждого проекта
- Генерирует ссылки на Google поиск
- Сохраняет всё в `data/project_resources.json`

**Пример вывода:**
```json
{
  "Sherlock": {
    "youtube": [
      {"query": "Sherlock tutorial", "url": "https://youtube.com/..."},
      {"query": "Sherlock обзор", "url": "https://youtube.com/..."}
    ],
    "google": [...]
  }
}
```

**Использование:**
```bash
python3 resources_finder.py
```

---

### 3. `youtube_finder.py`
**Назначение:** Поиск реальных YouTube видео (требует стабильный интернет)

**Что делает:**
- Ищет видео через Invidious API (без API key)
- Находит русскоязычные туториалы
- Возвращает информацию о видео (название, канал, длительность)

**Использование:**
```bash
python3 youtube_finder.py
```

---

### 4. `auto_fetch_info.sh`
**Назначение:** Запуск всех скриптов вместе

**Использование:**
```bash
./auto_fetch_info.sh
```

---

## 📊 Результаты

После запуска скриптов:

1. **Описания проектов** обновлены в API
2. **Файл ресурсов** сохранён в `data/project_resources.json`
3. **64 проекта** с полной информацией

---

## 🔧 Интеграция с frontend

Для отображения ссылок на ресурсы в frontend:

1. Загрузите `project_resources.json` в приложение
2. Добавьте кнопку "📚 Ресурсы" к каждому проекту
3. При клике показывайте ссылки на:
   - YouTube туториалы
   - Google поиск
   - Официальную документацию

---

## 🚀 Быстрый старт

```bash
cd /workspaces/Test/github-runner

# Запуск всех скриптов
./auto_fetch_info.sh

# Или по отдельности
cd backend
python3 repo_info_ai.py      # Генерация описаний
python3 resources_finder.py   # Генерация ссылок
```

---

## ⚠️ Ограничения

- **GitHub API rate limit:** 60 запросов/час без токена
- **YouTube API:** Invidious инстансы могут быть недоступны
- **Скорость:** ~1 проект в секунду (rate limiting)

---

## 📝 Примеры

### Генерация для одного проекта
```python
from repo_info_ai import process_single_project

result = process_single_project(
    'https://github.com/sherlock-project/sherlock',
    category='osint'
)
print(result['description'])
```

### Поиск видео
```python
from youtube_finder import search_russian_tutorials

videos = search_russian_tutorials('nmap tutorial')
for video in videos:
    print(f"{video['title']} - {video['url']}")
```
