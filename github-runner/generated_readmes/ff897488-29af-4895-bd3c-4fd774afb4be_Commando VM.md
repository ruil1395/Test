# 🚀 Commando VM

🛡️ **Commando VM** — инструмент для аудита безопасности и пентестинга.

---

## 📊 Информация

| Параметр | Значение |
|----------|----------|
| ⭐ Звёзды | 7,527 |
| 💻 Язык | PowerShell |
| 📁 Категория | SECURITY |
| 🔗 GitHub | [https://github.com/mandiant/commando-vm](https://github.com/mandiant/commando-vm) |

---

## 📖 Описание

💻 Windows VM для пентестинга от Mandiant. Инструменты для оффенсивной безопасности.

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
git clone https://github.com/mandiant/commando-vm
cd commando-vm

# Установка зависимостей
pip3 install -r requirements.txt
```

---

## 💡 Использование

```bash
python3 commando-vm.py [OPTIONS] TARGET
```

### Примеры

```bash
# Базовое использование
commando-vm target.com

# С опциями
commando-vm -v --output results.txt target
```

---

## 🎯 Примеры использования

### Пример 1: Базовое сканирование
```bash
commando-vm example.com
```

### Пример 2: Расширенный режим
```bash
commando-vm --deep-scan --threads 10 target.com
```

### Пример 3: Экспорт результатов
```bash
commando-vm --export json -o results.json target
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
- [GitHub Wiki](https://github.com/mandiant/commando-vm/wiki)
- [Issues](https://github.com/mandiant/commando-vm/issues)
- [Discussions](https://github.com/mandiant/commando-vm/discussions)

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

- 📧 GitHub Issues: [https://github.com/mandiant/commando-vm/issues](https://github.com/mandiant/commando-vm/issues)
- 💬 Discussions: [https://github.com/mandiant/commando-vm/discussions](https://github.com/mandiant/commando-vm/discussions)

---

**⚠️ Важно:** Используйте этот инструмент только в законных целях и на системах, на которые у вас есть разрешение.

---

*README сгенерирован автоматически для GitHub Runner App* 🚀
