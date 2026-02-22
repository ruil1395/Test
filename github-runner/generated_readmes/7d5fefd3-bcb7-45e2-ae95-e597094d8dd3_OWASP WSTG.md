# 🚀 OWASP WSTG

🛡️ **OWASP WSTG** — инструмент для аудита безопасности и пентестинга.

---

## 📊 Информация

| Параметр | Значение |
|----------|----------|
| ⭐ Звёзды | 8,859 |
| 💻 Язык | N/A |
| 📁 Категория | SECURITY |
| 🔗 GitHub | [https://github.com/OWASP/wstg](https://github.com/OWASP/wstg) |

---

## 📖 Описание

📖 Полное руководство по тестированию безопасности веб-приложений от OWASP.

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
git clone https://github.com/OWASP/wstg
cd owasp-wstg

# Установка зависимостей
pip3 install -r requirements.txt
```

---

## 💡 Использование

```bash
python3 owasp-wstg.py [OPTIONS] TARGET
```

### Примеры

```bash
# Базовое использование
owasp-wstg target.com

# С опциями
owasp-wstg -v --output results.txt target
```

---

## 🎯 Примеры использования

### Пример 1: Базовое сканирование
```bash
owasp-wstg example.com
```

### Пример 2: Расширенный режим
```bash
owasp-wstg --deep-scan --threads 10 target.com
```

### Пример 3: Экспорт результатов
```bash
owasp-wstg --export json -o results.json target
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
- [GitHub Wiki](https://github.com/OWASP/wstg/wiki)
- [Issues](https://github.com/OWASP/wstg/issues)
- [Discussions](https://github.com/OWASP/wstg/discussions)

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

- 📧 GitHub Issues: [https://github.com/OWASP/wstg/issues](https://github.com/OWASP/wstg/issues)
- 💬 Discussions: [https://github.com/OWASP/wstg/discussions](https://github.com/OWASP/wstg/discussions)

---

**⚠️ Важно:** Используйте этот инструмент только в законных целях и на системах, на которые у вас есть разрешение.

---

*README сгенерирован автоматически для GitHub Runner App* 🚀
