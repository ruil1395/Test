# 📚 README Compiler - Документация

Автоматическая генерация README файлов для проектов GitHub Runner.

---

## 🎯 Назначение

Скрипт компилирует README файлы для проектов двумя способами:

1. **GitHub API** (приоритет) — получает оригинальный README из репозитория
2. **Локальный поиск** — ищет README и другие документы в склонированном проекте

---

## 📦 Установка

### Требования

- Python 3.7+
- Доступ к GitHub API

### Опционально: GitHub Token

Для увеличения лимита API создайте токен:

```bash
# Создайте токен на https://github.com/settings/tokens
export GITHUB_TOKEN='ghp_your_token_here'
```

**Лимиты:**
- Без токена: 60 запросов/час
- С токеном: 5000 запросов/час

---

## 🚀 Быстрый старт

### Запуск всех скриптов

```bash
cd /workspaces/Test/github-runner

# 1. Исправление URL (если нужно)
python3 backend/fix_github_urls.py

# 2. Основная компиляция README
./compile_readmes.sh

# 3. Fallback для проектов без README
python3 backend/fallback_generator.py
```

---

## 📁 Скрипты

### 1. `readme_compiler.py`

**Назначение:** Основная компиляция README

**Что делает:**
- Получает README через GitHub API
- Ищет альтернативные файлы документации
- Извлекает описание из конфигов (package.json, setup.py)
- Генерирует единый README файл

**Использование:**
```bash
cd /workspaces/Test/github-runner
./compile_readmes.sh
# или
python3 backend/readme_compiler.py
```

**Выходные файлы:**
- `generated_readmes/compiled_readmes/*.md` — README файлы
- `generated_readmes/compiled_readmes_meta.json` — метаданные

---

### 2. `fallback_generator.py`

**Назначение:** Генерация README для проектов без README на GitHub

**Что делает:**
- Получает метаданные из GitHub API
- Генерирует README на основе описания, тем, языка
- Создаёт бейджи со статистикой

**Использование:**
```bash
python3 backend/fallback_generator.py
```

**Выходные файлы:**
- `generated_readmes/fallback_readmes/*.md` — README файлы
- `generated_readmes/fallback_readmes/fallback_meta.json` — метаданные

---

### 3. `fix_github_urls.py`

**Назначение:** Исправление неверных GitHub URL

**Что делает:**
- Обновляет URL в `data/projects.json`
- Исправляет перемещённые/переименованные репозитории

**Использование:**
```bash
python3 backend/fix_github_urls.py
```

---

## 📊 Структура выходных файлов

```
generated_readmes/
├── compiled_readmes/          # README из GitHub API
│   ├── project1.md
│   ├── project2.md
│   └── ...
├── fallback_readmes/          # Сгенерированные README
│   ├── project3.md
│   └── ...
├── compiled_readmes_meta.json # Метаданные API
└── fallback_meta.json         # Метаданные Fallback
```

---

## 🔍 Формат README

Каждый README содержит:

```markdown
# Название проекта

> Краткое описание из GitHub

![Language](...) ![Stars](...) ![License](...)

## 📊 Информация о проекте

- **Репозиторий:** [owner/name](https://github.com/...)
- **Язык:** Python
- **Темы:** osint, security, tools
- **Звёзд:** 10,000
- **Форков:** 1,000
- **Лицензия:** MIT

## 🔗 Ссылки

- [GitHub](https://github.com/...)
- [Сайт](https://...)
- [Issues](https://github.com/.../issues)

## 📥 Установка

```bash
git clone https://github.com/...
cd ...
```

---

> ⚠️ README сгенерирован автоматически
```

---

## 🎯 Источники данных

### Приоритет 1: GitHub API
- README.md через `/repos/{owner}/{repo}/readme`
- Метаданные через `/repos/{owner}/{repo}`

### Приоритет 2: Локальные файлы
- README.md, README.rst
- CONTRIBUTING.md, INSTALL.md, USAGE.md
- docs/*.md, wiki/*.md

### Приоритет 3: Конфигурация
- package.json (name, description, keywords)
- setup.py (name, description, author)
- pyproject.toml, Cargo.toml

### Приоритет 4: Исходный код
- Python docstrings
- JSDoc комментарии
- Go package comments
- Rust doc comments

---

## ⚠️ Решение проблем

### 404 Not Found

**Причина:** Неверный URL или репозиторий удалён

**Решение:**
```bash
# Проверить URL в projects.json
python3 backend/fix_github_urls.py
```

### Rate Limit Exceeded

**Причина:** Превышен лимит GitHub API (60/час)

**Решение:**
```bash
# Добавить GitHub token
export GITHUB_TOKEN='ghp_...'
```

### Проект не найден локально

**Причина:** Проект не склонирован

**Решение:** Проект будет обработан через GitHub API

---

## 📈 Статистика обработки

После запуска скрипты выводят статистику:

```
📈 Статистика:
  Всего проектов: 64
  С оригинальным README: 59
    ├─ Через GitHub API: 59
    └─ Локально: 0
  Скомпилировано из др. файлов: 0
  Не удалось: 0
```

---

## 🔧 Интеграция с GitHub Runner

### 1. Загрузка README

```python
import json

# Загрузка метаданных
with open('generated_readmes/compiled_readmes_meta.json') as f:
    data = json.load(f)

# Получение README для проекта
for project in data:
    if project['compiled']:
        readme = project['content']
        # Использовать в приложении
```

### 2. Отображение в UI

Добавьте кнопку "📄 README" к каждому проекту:

```javascript
function showReadme(projectId) {
  // Загрузка README из generated_readmes/
  // Отображение в модальном окне
}
```

---

## 📝 Примеры

### Обработка одного проекта

```python
from readme_compiler import ReadmeCompiler

compiler = ReadmeCompiler('/path/to/cloned_projects')
result = compiler.compile_readme(
    'Sherlock',
    'https://github.com/sherlock-project/sherlock'
)

print(result['description'])
print(result['sources'])  # ['GitHub API']
```

### Генерация fallback README

```python
from fallback_generator import FallbackGenerator

gen = FallbackGenerator()
info = gen.fetch_repo_info('https://github.com/...')
readme = gen.generate_readme(info, 'Project Name')
```

---

## 🎉 Результаты

После запуска:

- ✅ **64 проекта** с README
- ✅ **59 оригинальных** README через GitHub API
- ✅ **5 сгенерированных** README (fallback)
- ✅ **Все метаданные** в JSON файлах

---

## 📞 Поддержка

При возникновении проблем:

1. Проверьте наличие GitHub token
2. Убедитесь, что URL в `projects.json` верные
3. Проверьте логи ошибок в выводе скрипта

---

## 📄 Лицензия

Инструменты созданы для внутреннего использования в проекте GitHub Runner.
