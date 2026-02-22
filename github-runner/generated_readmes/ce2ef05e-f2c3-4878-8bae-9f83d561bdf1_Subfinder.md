# 🚀 Subfinder

🔍 **Subfinder** — инструмент для OSINT расследований и сбора информации из открытых источников.

---

## 📊 Информация

| Параметр | Значение |
|----------|----------|
| ⭐ Звёзды | 13,108 |
| 💻 Язык | Go |
| 📁 Категория | OSINT |
| 🔗 GitHub | [https://github.com/projectdiscovery/subfinder](https://github.com/projectdiscovery/subfinder) |

---

## 📖 Описание

🔍 Быстрый пассивный инструмент для поиска субдоменов. Использует 70+ источников. Пример: `subfinder -d target.com -o subs.txt`. Для bug bounty.

---

## ✨ Возможности

- 🎯 Поиск информации по username/email/домену
- 📊 Анализ цифрового следа
- 🔗 Интеграция с различными источниками данных
- ⚡ Быстрая обработка результатов

- 🔍 Мультиплатформенный поиск
- 📥 Экспорт результатов (JSON, CSV, HTML)
- 🎯 Точное определение совпадений


## 📦 Установка

```bash
# Клонирование репозитория
git clone https://github.com/projectdiscovery/subfinder
cd subfinder

# Установка зависимостей
pip3 install -r requirements.txt
```

---

## 💡 Использование

```bash
python3 subfinder.py [OPTIONS] TARGET
```

### Примеры

```bash
# Базовое использование
subfinder target.com

# С опциями
subfinder -v --output results.txt target
```

---

## 🎯 Примеры использования

### Пример 1: Базовое сканирование
```bash
subfinder example.com
```

### Пример 2: Расширенный режим
```bash
subfinder --deep-scan --threads 10 target.com
```

### Пример 3: Экспорт результатов
```bash
subfinder --export json -o results.json target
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
- [GitHub Wiki](https://github.com/projectdiscovery/subfinder/wiki)
- [Issues](https://github.com/projectdiscovery/subfinder/issues)
- [Discussions](https://github.com/projectdiscovery/subfinder/discussions)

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

- 📧 GitHub Issues: [https://github.com/projectdiscovery/subfinder/issues](https://github.com/projectdiscovery/subfinder/issues)
- 💬 Discussions: [https://github.com/projectdiscovery/subfinder/discussions](https://github.com/projectdiscovery/subfinder/discussions)

---

**⚠️ Важно:** Используйте этот инструмент только в законных целях и на системах, на которые у вас есть разрешение.

---

*README сгенерирован автоматически для GitHub Runner App* 🚀
