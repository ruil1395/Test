# 🔑 Инструкция по добавлению GitHub Token

## Быстрая настройка

### 1. Создайте токен

1. Перейдите на: **https://github.com/settings/tokens**
2. Нажмите **"Generate new token (classic)"**
3. Введите название: `README Loader`
4. Выберите права: ✅ **public_repo**
5. Нажмите **"Generate token"**
6. **Скопируйте токен** (вида `ghp_xxxxxxxxxxxxxxxxxxxx`)

### 2. Добавьте токен в приложение

Откройте файл:
```
/workspaces/Test/github-runner/backend/.env
```

Добавьте строку:
```env
GITHUB_TOKEN=ghp_ВАШ_ТОКЕН_ЗДЕСЬ
```

### 3. Запустите скрипт

```bash
cd /workspaces/Test/github-runner/backend
python3 readme_translator.py
```

## 📊 Что делает скрипт

1. **Загружает** README из 64 GitHub репозиториев
2. **Переводит** заголовки на русский язык
3. **Форматирует** текст
4. **Сохраняет** в папку `/workspaces/Test/github-runner/readmes/`

## ⏱️ Время выполнения

- С токеном: ~2-3 минуты (без rate limit)
- Без токена: 60+ минут (с ожиданием rate limit)

## 📁 Результат

После выполнения в папке `readmes/` появятся:

- `index.json` — индекс всех README
- `ID_Название.md` — отформатированные README файлы

## 🔒 Безопасность

- Токен хранится только локально
- `.env` добавлен в `.gitignore`
- Никогда не публикуйте токен

---

**После добавления токена скрипт загрузит все README автоматически!** 🚀
