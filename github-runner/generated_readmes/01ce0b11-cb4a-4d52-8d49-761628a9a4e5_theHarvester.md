# 🚀 theHarvester

🔍 **theHarvester** — инструмент для OSINT расследований и сбора информации из открытых источников.

---

## 📊 Информация

| Параметр | Значение |
|----------|----------|
| ⭐ Звёзды | 15,687 |
| 💻 Язык | Python |
| 📁 Категория | OSINT |
| 🔗 GitHub | [https://github.com/laramies/theHarvester](https://github.com/laramies/theHarvester) |

---

## 📖 Описание

📧 Сбор email, субдоменов, имён из поисковиков (Google, Bing, LinkedIn). Пример: `python theHarvester.py -d target.com -b google`. Для разведки в OSINT.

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
git clone https://github.com/laramies/theHarvester
cd theharvester

# Установка зависимостей
pip3 install -r requirements.txt
```

---

## 💡 Использование

```bash
python3 theharvester.py [OPTIONS] TARGET
```

### Примеры

```bash
# Базовое использование
theharvester target.com

# С опциями
theharvester -v --output results.txt target
```

---

## 🎯 Примеры использования

### Пример 1: Базовое сканирование
```bash
theharvester example.com
```

### Пример 2: Расширенный режим
```bash
theharvester --deep-scan --threads 10 target.com
```

### Пример 3: Экспорт результатов
```bash
theharvester --export json -o results.json target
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
- [GitHub Wiki](https://github.com/laramies/theHarvester/wiki)
- [Issues](https://github.com/laramies/theHarvester/issues)
- [Discussions](https://github.com/laramies/theHarvester/discussions)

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

- 📧 GitHub Issues: [https://github.com/laramies/theHarvester/issues](https://github.com/laramies/theHarvester/issues)
- 💬 Discussions: [https://github.com/laramies/theHarvester/discussions](https://github.com/laramies/theHarvester/discussions)

---

**⚠️ Важно:** Используйте этот инструмент только в законных целях и на системах, на которые у вас есть разрешение.

---

*README сгенерирован автоматически для GitHub Runner App* 🚀
