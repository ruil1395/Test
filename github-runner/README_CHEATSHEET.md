# 📖 Шпаргалка по README для GitHub Runner

## 🎯 Что есть

| Тип | Где | Сколько | Язык |
|-----|-----|---------|------|
| 🇷🇺 Русские README | `generated_readmes/readmes_ru/` | 64 | Русский |
| 🇬🇧 Оригинал API | `compiled_readmes_meta.json` | 59 | Английский |
| 🔄 Fallback | `generated_readmes/fallback_readmes/` | 5 | Английский |

---

## 🚀 Быстрый старт

```bash
cd /workspaces/Test/github-runner

# Всё сразу
./generate_all_readmes.sh

# Или по отдельности
python3 backend/readme_translator.py  # Только русские README
```

---

## 📁 Где что брать

### Русские README (рекомендуется)

```bash
ls generated_readmes/readmes_ru/*.md
```

Примеры:
- `nmap.md`
- `Sherlock - Поиск пользователей.md`
- `jq - JSON процессор.md`

### Оригинальные README

```bash
# В JSON файле (контент в поле 'content')
cat generated_readmes/compiled_readmes_meta.json | jq '.[] | {name: .project_name, has_readme: .compiled}'
```

---

## 📊 Структура русского README

```markdown
# Название

> Описание на русском

![Language](...) ![Stars](...)

**Категория:** 🔍 OSINT

## 📊 Информация
- Репозиторий
- Язык
- Звёзды

## 🔗 Ссылки
- GitHub
- Сайт
- Issues

## 📥 Установка
git clone ...

## 💡 Пример
команда
```

---

## 🔧 Скрипты

| Скрипт | Зачем |
|--------|-------|
| `readme_translator.py` | Русские README |
| `readme_compiler.py` | Оригинал из API |
| `fallback_generator.py` | Для проектов без README |
| `fix_github_urls.py` | Исправить URL |

---

## 📝 Пример использования в коде

```javascript
// Загрузка русского README
const fs = require('fs');
const name = 'nmap';
const readme = fs.readFileSync(
  `generated_readmes/readmes_ru/${name}.md`,
  'utf-8'
);
```

```python
# Python
import json

# Загрузка метаданных
with open('generated_readmes/readmes_ru/readmes_ru_meta.json') as f:
    meta = json.load(f)

# Поиск файла для проекта
project = next(p for p in meta if p['project_name'] == 'nmap')
readme_file = project['file']
```

---

## ⚠️ Важно

- ✅ **64 проекта** с русскими README
- ⚠️ **5 проектов** без русского описания (только английский)
- 📁 Все файлы в `generated_readmes/`

---

## 📞 Помощь

```bash
# Проверка что есть
ls -la generated_readmes/

# Количество файлов
find generated_readmes -name "*.md" | wc -l

# Проверка проекта
cat generated_readmes/readmes_ru/readmes_ru_meta.json | jq '.[] | select(.project_name | contains("nmap"))'
```

---

**Обновлено:** 21 февраля 2026
