# 🚀 dirsearch

🛡️ **dirsearch** — инструмент для аудита безопасности и пентестинга.

---

## 📊 Информация

| Параметр | Значение |
|----------|----------|
| ⭐ Звёзды | 14,010 |
| 💻 Язык | Python |
| 📁 Категория | SECURITY |
| 🔗 GitHub | [https://github.com/maurosoria/dirsearch](https://github.com/maurosoria/dirsearch) |

---

## 📖 Описание

🗂️ Сканер путей и файлов веб-сервера. Брутфорс директорий с словарём. Пример: `python dirsearch.py -u https://target.com -e php,html`. Для пентестинга.

---

## ✨ Возможности

- 🔒 Сканирование уязвимостей
- 🎯 Тестирование на проникновение
- 📊 Детальные отчёты
- ⚡ Автоматизация проверок

- 🛡️ Обнаружение уязвимостей
- 📊 Генерация отчётов
- 🎯 Точное сканирование


## 📦 Установка

```bash
# Клонирование репозитория
git clone https://github.com/maurosoria/dirsearch
cd dirsearch

# Установка зависимостей
pip3 install -r requirements.txt
```

---

## 💡 Использование

```bash
python3 dirsearch.py [OPTIONS] TARGET
```

### Примеры

```bash
# Базовое использование
dirsearch target.com

# С опциями
dirsearch -v --output results.txt target
```

---

## 🎯 Примеры использования

### Пример 1: Базовое сканирование
```bash
dirsearch example.com
```

### Пример 2: Расширенный режим
```bash
dirsearch --deep-scan --threads 10 target.com
```

### Пример 3: Экспорт результатов
```bash
dirsearch --export json -o results.json target
```

---

## ⚙️ Конфигурация

При необходимости создайте файл конфигурации:

```bash
cp config.example.json config.json
```

Отредактируйте `config.json` согласно вашим требованиям.

---

## 📚 Документация

Полная документация доступна в репозитории:
- [GitHub Wiki](https://github.com/maurosoria/dirsearch/wiki)
- [Issues](https://github.com/maurosoria/dirsearch/issues)
- [Discussions](https://github.com/maurosoria/dirsearch/discussions)

---

## 🤝 Вклад в проект

1. Fork репозиторий
2. Создайте ветку (`git checkout -b feature/AmazingFeature`)
3. Закоммитьте изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в ветку (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

---

## 📝 Лицензия

Этот проект распространяется под лицензией MIT. Подробности в файле LICENSE в репозитории.

---

## 🙏 Благодарности

- Авторам и контрибьюторам проекта
- Open Source сообществу
- Всем кто использует и улучшает проект

---

## 📞 Поддержка

- 📧 GitHub Issues: [https://github.com/maurosoria/dirsearch/issues](https://github.com/maurosoria/dirsearch/issues)
- 💬 Discussions: [https://github.com/maurosoria/dirsearch/discussions](https://github.com/maurosoria/dirsearch/discussions)

---

**⚠️ Важно:** Используйте этот инструмент только в законных целях и на системах, на которые у вас есть разрешение.

---

*README сгенерирован автоматически для GitHub Runner App* 🚀
