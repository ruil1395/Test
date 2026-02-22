#!/usr/bin/env python3
"""
Генератор подробных README для проектов на основе данных API
"""

import requests
import os

# Данные для генерации
PROJECT_TEMPLATES = {
    'osint': {
        'intro': "🔍 **{name}** — инструмент для OSINT расследований и сбора информации из открытых источников.",
        'features': [
            "🎯 Поиск информации по username/email/домену",
            "📊 Анализ цифрового следа",
            "🔗 Интеграция с различными источниками данных",
            "⚡ Быстрая обработка результатов"
        ],
        'usage': "python3 {name}.py [OPTIONS] TARGET",
        'install': "pip3 install -r requirements.txt"
    },
    'security': {
        'intro': "🛡️ **{name}** — инструмент для аудита безопасности и пентестинга.",
        'features': [
            "🔒 Сканирование уязвимостей",
            "🎯 Тестирование на проникновение",
            "📊 Детальные отчёты",
            "⚡ Автоматизация проверок"
        ],
        'usage': "python3 {name}.py [OPTIONS] TARGET",
        'install': "pip3 install -r requirements.txt"
    },
    'network': {
        'intro': "🌐 **{name}** — инструмент для сетевого анализа и аудита.",
        'features': [
            "📡 Сканирование сети",
            "🔍 Анализ трафика",
            "📊 Мониторинг активности",
            "⚡ Высокая производительность"
        ],
        'usage': "{name} [OPTIONS] TARGET",
        'install': "apt install {name} # или из исходников"
    },
    'utils': {
        'intro': "🛠️ **{name}** — полезная утилита для разработчиков и системных администраторов.",
        'features': [
            "⚡ Быстрая работа",
            "🎯 Удобный CLI интерфейс",
            "📊 Обработка данных",
            "🔧 Гибкая настройка"
        ],
        'usage': "{name} [OPTIONS] INPUT",
        'install': "pip3 install {name} # или из репозитория"
    },
    'dev': {
        'intro': "💻 **{name}** — инструмент для разработки и автоматизации.",
        'features': [
            "🚀 Ускорение разработки",
            "🎯 Интеграция с популярными инструментами",
            "📊 Расширенные возможности",
            "🔧 Гибкая конфигурация"
        ],
        'usage': "Смотрите документацию",
        'install': "Следуйте инструкции в репозитории"
    }
}


def generate_readme(project):
    """Генерация README для проекта"""
    name = project['name']
    category = project['categoryId']
    description = project.get('description', '')
    stars = project.get('stars', 0)
    language = project.get('language', '')
    github_url = project['githubUrl']
    
    # Шаблон для категории
    template = PROJECT_TEMPLATES.get(category, PROJECT_TEMPLATES['utils'])
    
    # Генерация контента
    readme = f"""# 🚀 {name}

{template['intro'].format(name=name)}

---

## 📊 Информация

| Параметр | Значение |
|----------|----------|
| ⭐ Звёзды | {stars:,} |
| 💻 Язык | {language or 'N/A'} |
| 📁 Категория | {category.upper()} |
| 🔗 GitHub | [{github_url}]({github_url}) |

---

## 📖 Описание

{description}

---

## ✨ Возможности

"""
    
    # Добавляем возможности из шаблона
    for feature in template['features']:
        readme += f"- {feature}\n"
    
    # Дополнительные возможности на основе категории
    if category == 'osint':
        readme += """
- 🔍 Мультиплатформенный поиск
- 📥 Экспорт результатов (JSON, CSV, HTML)
- 🎯 Точное определение совпадений
"""
    elif category == 'security':
        readme += """
- 🛡️ Обнаружение уязвимостей
- 📊 Генерация отчётов
- 🎯 Точное сканирование
"""
    elif category == 'network':
        readme += """
- 🌐 Сканирование портов и сервисов
- 📡 Анализ протоколов
- 🎯 Обнаружение устройств
"""
    
    readme += f"""

## 📦 Установка

```bash
# Клонирование репозитория
git clone {github_url}
cd {name.replace(' ', '-').lower()}

# Установка зависимостей
{template['install'].format(name=name.replace(' ', '-').lower())}
```

---

## 💡 Использование

```bash
{template['usage'].format(name=name.replace(' ', '-').lower())}
```

### Примеры

```bash
# Базовое использование
{name.replace(' ', '-').lower()} target.com

# С опциями
{name.replace(' ', '-').lower()} -v --output results.txt target
```

---

## 🎯 Примеры использования

### Пример 1: Базовое сканирование
```bash
{name.replace(' ', '-').lower()} example.com
```

### Пример 2: Расширенный режим
```bash
{name.replace(' ', '-').lower()} --deep-scan --threads 10 target.com
```

### Пример 3: Экспорт результатов
```bash
{name.replace(' ', '-').lower()} --export json -o results.json target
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
- [GitHub Wiki]({github_url}/wiki)
- [Issues]({github_url}/issues)
- [Discussions]({github_url}/discussions)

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

- 📧 GitHub Issues: [{github_url}/issues]({github_url}/issues)
- 💬 Discussions: [{github_url}/discussions]({github_url}/discussions)

---

**⚠️ Важно:** Используйте этот инструмент только в законных целях и на системах, на которые у вас есть разрешение.

---

*README сгенерирован автоматически для GitHub Runner App* 🚀
"""
    
    return readme


def main():
    """Основная функция"""
    api_base = 'http://localhost:3001'
    
    # Получаем все проекты
    print("📥 Загрузка проектов...")
    response = requests.get(f'{api_base}/api/data', timeout=10)
    if response.status_code != 200:
        print("❌ Не удалось получить данные")
        return
    
    data = response.json()
    projects = data.get('projects', [])
    print(f"✅ Найдено проектов: {len(projects)}")
    
    # Создаём директорию
    readme_dir = '/workspaces/Test/github-runner/generated_readmes'
    os.makedirs(readme_dir, exist_ok=True)
    
    # Генерация README для каждого проекта
    generated = 0
    
    for i, project in enumerate(projects):
        print(f"\n[{i+1}/{len(projects)}] {project['name']}")
        
        readme = generate_readme(project)
        
        # Сохранение
        safe_name = "".join(c for c in project['name'][:50] if c.isalnum() or c in ' -_').strip()
        filename = f"{project['id']}_{safe_name}.md"
        filepath = os.path.join(readme_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(readme)
        
        print(f"  ✅ Создан: {filename}")
        generated += 1
    
    # Итоги
    print(f"\n{'='*50}")
    print(f"✅ Сгенерировано README: {generated}")
    print(f"📁 Папка: {readme_dir}")
    
    # Создаём индекс
    index = []
    for project in projects:
        index.append({
            'id': project['id'],
            'name': project['name'],
            'category': project['categoryId'],
            'file': f"{project['id']}_{project['name'][:50]}.md"
        })
    
    import json
    with open(os.path.join(readme_dir, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    
    print(f"📑 Индекс: index.json")


if __name__ == '__main__':
    print("🚀 README Generator")
    print("="*50)
    main()
