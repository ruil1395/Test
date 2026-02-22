#!/usr/bin/env python3
"""
README Translator - Перевод описаний проектов на русский язык

Генерирует краткие README на русском для всех проектов.
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Optional

# Простые переводы технических терминов
TRANSLATIONS = {
    'security': 'безопасность',
    'scanner': 'сканер',
    'tool': 'инструмент',
    'framework': 'фреймворк',
    'library': 'библиотека',
    'network': 'сеть',
    'analysis': 'анализ',
    'monitoring': 'мониторинг',
    'vulnerability': 'уязвимость',
    'pentest': 'пентест',
    'osint': 'OSINT',
    'search': 'поиск',
    'finder': 'поисковик',
    'manager': 'менеджер',
    'viewer': 'просмотрщик',
}

# Категории на русском
CATEGORY_NAMES = {
    'osint': '🔍 OSINT',
    'security': '🔒 Безопасность',
    'network': '🌐 Сеть',
    'utils': '🛠️ Утилиты',
    'dev': '💻 Разработка',
}


def translate_description(text: str) -> str:
    """Простой перевод описания"""
    if not text:
        return ''
    
    # Для коротких текстов - оставляем как есть
    if len(text) < 50:
        return text
    
    # Заменяем некоторые слова
    result = text
    for eng, rus in TRANSLATIONS.items():
        if eng.lower() in result.lower():
            result = re.sub(
                r'\b' + eng + r'\b',
                rus,
                result,
                flags=re.IGNORECASE
            )
    
    return result


def generate_russian_readme(project: dict, github_info: None = None) -> str:
    """Генерация README на русском языке"""
    
    name = project.get('name', '')
    description = project.get('description', '')
    language = project.get('language', '')
    stars = project.get('stars', 0)
    category = project.get('categoryId', '')
    github_url = project.get('githubUrl', '')
    
    # ПРИОРИТЕТ: Описание из projects.json (оно уже на русском!)
    # GitHub API используем только для звёзд, языка и другой статистики
    # НО НЕ для описания
    
    if github_info:
        # Берём только технические данные, описание НЕ берём
        language = language or github_info.get('language', '')
        stars = stars or github_info.get('stargazers_count', 0)
    
    # Если описания нет в projects.json, пробуем перевести из GitHub
    if not description and github_info and github_info.get('description'):
        # Простой перевод некоторых терминов
        en_desc = github_info.get('description', '')
        description = translate_description(en_desc)
    
    # Формируем описание
    readme = f"# {name}\n\n"
    
    if description:
        readme += f"> {description}\n\n"
    
    # Бейджи
    badges = []
    if language:
        lang_ru = {
            'Python': 'Python',
            'JavaScript': 'JavaScript',
            'TypeScript': 'TypeScript',
            'C': 'C',
            'C++': 'C++',
            'Java': 'Java',
            'Go': 'Go',
            'Rust': 'Rust',
            'Ruby': 'Ruby',
            'HTML': 'HTML',
            'Shell': 'Shell',
            'Vim Script': 'Vim',
            'CodeQL': 'CodeQL',
        }.get(language, language)
        badges.append(f"![Language](https://img.shields.io/badge/language-{lang_ru}-blue)")
    
    if stars:
        badges.append(f"![Stars](https://img.shields.io/badge/stars-{stars:,}-yellow)")
    
    if badges:
        readme += ' '.join(badges) + '\n\n'
    
    # Категория
    if category:
        cat_name = CATEGORY_NAMES.get(category, category)
        readme += f"**Категория:** {cat_name}\n\n"
    
    # Основная информация
    readme += "## 📊 Информация\n\n"
    readme += f"- **Репозиторий:** [{name}]({github_url})\n"
    
    if language:
        readme += f"- **Язык:** {language}\n"
    
    if stars:
        readme += f"- **Звёзд:** {stars:,}\n"
    
    readme += "\n"
    
    # Ссылки
    readme += "## 🔗 Ссылки\n\n"
    readme += f"- [GitHub]({github_url})\n"
    
    if github_info and github_info.get('homepage'):
        readme += f"- [Сайт]({github_info['homepage']})\n"
    
    readme += f"- [Issues]({github_url}/issues)\n\n"
    
    # Установка
    readme += "## 📥 Установка\n\n"
    readme += f"```bash\ngit clone {github_url}.git\n"
    readme += f"cd \"{name}\"\n```\n\n"
    
    # Пример использования (если есть в projects.json)
    if 'Пример:' in description or 'пример:' in description.lower():
        readme += "## 💡 Пример использования\n\n"
        # Извлекаем пример из описания
        example_match = re.search(r'[Пп]ример:\s*`([^`]+)`', description)
        if example_match:
            readme += f"```bash\n{example_match.group(1)}\n```\n\n"
    
    # Примечание
    readme += "---\n\n"
    readme += "> 📝 README сгенерирован автоматически на русском языке.\n"
    readme += f"> Оригинальная документация: [{github_url}]({github_url}/blob/master/README.md)\n"
    
    return readme


def process_all_projects():
    """Обработка всех проектов"""
    
    projects_json = '/workspaces/Test/github-runner/data/projects.json'
    meta_json = '/workspaces/Test/github-runner/generated_readmes/compiled_readmes_meta.json'
    output_dir = Path('/workspaces/Test/github-runner/generated_readmes/readmes_ru')
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Загрузка проектов
    with open(projects_json, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Загрузка метаданных GitHub API
    github_info_map = {}
    meta_path = Path(meta_json)
    if meta_path.exists():
        with open(meta_json, 'r', encoding='utf-8') as f:
            meta = json.load(f)
            for item in meta:
                if item.get('github_api_used'):
                    github_info_map[item['project_name']] = item.get('config_info', {})
    
    projects = data.get('projects', [])
    results = []
    
    print("🌍 Генерация README на русском языке")
    print("=" * 50)
    
    for i, project in enumerate(projects, 1):
        name = project.get('name', '')
        github_url = project.get('githubUrl', '')
        
        # Поиск GitHub info
        github_info = None
        
        # Поиск по имени проекта
        for key, info in github_info_map.items():
            if key.lower() in name.lower() or name.lower() in key.lower():
                github_info = info
                break
        
        # Генерация README
        readme_content = generate_russian_readme(project, github_info)
        
        # Сохранение
        filename = f"{name.replace('/', '_')}.md"
        filepath = output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        results.append({
            'project_name': name,
            'file': str(filepath),
            'has_github_info': github_info is not None
        })
        
        status = "✅" if github_info else "⚠️"
        print(f"[{i}/{len(projects)}] {status} {name}")
    
    # Сохранение метаданных
    meta_path = output_dir / 'readmes_ru_meta.json'
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print("\n" + "=" * 50)
    print(f"📁 Сохранено в: {output_dir}")
    print(f"📊 Метаданные: {meta_path}")
    print(f"✅ Всего: {len(results)}")
    
    with_ru = sum(1 for r in results if r['has_github_info'])
    print(f"🌍 С данными GitHub: {with_ru}")
    print(f"⚠️  Без данных GitHub: {len(results) - with_ru}")


if __name__ == '__main__':
    process_all_projects()
