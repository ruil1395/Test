#!/usr/bin/env python3
"""
Скрипт для автоматического сбора информации о GitHub репозиториях
Источники: GitHub API, YouTube, Google Search
"""

import requests
import json
import re
from urllib.parse import quote

# === GitHub API ===

def get_github_repo_info(repo_url):
    """Получение информации из GitHub API"""
    # Извлечение owner/repo из URL
    match = re.search(r'github\.com/([^/]+/[^/]+)', repo_url)
    if not match:
        return None
    
    repo_path = match.group(1).replace('.git', '')
    api_url = f'https://api.github.com/repos/{repo_path}'
    
    try:
        response = requests.get(api_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                'name': data.get('name', ''),
                'description': data.get('description', ''),
                'stars': data.get('stargazers_count', 0),
                'forks': data.get('forks_count', 0),
                'language': data.get('language', ''),
                'topics': data.get('topics', []),
                'readme_url': f"https://raw.githubusercontent.com/{repo_path}/main/README.md"
            }
    except Exception as e:
        print(f"GitHub API error: {e}")
    
    return None


def get_readme_content(readme_url):
    """Получение содержимого README"""
    try:
        response = requests.get(readme_url, timeout=10)
        if response.status_code == 200:
            return response.text[:2000]  # Первые 2000 символов
    except:
        pass
    return None


# === YouTube Search ===

def search_youtube_tutorials(repo_name, limit=5):
    """Поиск туториалов на YouTube"""
    # Используем YouTube Data API (нужен API key) или альтернативу
    query = f"{repo_name} tutorial review"
    
    # Бесплатная альтернатива через RSS
    rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id="
    
    # Для демонстрации - заглушка
    return [
        {
            'title': f'{repo_name} - Полный обзор и туториал',
            'url': f'https://www.youtube.com/results?search_query={quote(repo_name + " tutorial")}',
            'type': 'search'
        }
    ]


# === Google Search ===

def search_google_docs(repo_name):
    """Поиск документации и статей"""
    query = f"{repo_name} documentation usage examples"
    return {
        'google_search': f'https://www.google.com/search?q={quote(query)}',
        'github_search': f'https://github.com/search?q={quote(repo_name)}&type=code'
    }


# === Генерация описания ===

def generate_description(repo_info, readme=None):
    """Генерация описания на основе собранных данных"""
    if not repo_info:
        return None
    
    parts = []
    
    # Название и язык
    if repo_info.get('language'):
        parts.append(f"Язык: {repo_info['language']}")
    
    # Звёзды
    if repo_info.get('stars', 0) > 0:
        stars = repo_info['stars']
        if stars >= 1000:
            parts.append(f"⭐ {stars/1000:.1f}k")
        else:
            parts.append(f"⭐ {stars}")
    
    # Topics
    if repo_info.get('topics'):
        topics = ', '.join(repo_info['topics'][:5])
        parts.append(f"Темы: {topics}")
    
    # Описание из GitHub
    if repo_info.get('description'):
        desc = repo_info['description'][:150]
        parts.append(f"📖 {desc}")
    
    # Примеры из README
    if readme:
        # Поиск примеров использования
        examples = re.findall(r'```(?:bash|python|sh)?\n(.*?)```', readme, re.DOTALL)
        if examples:
            parts.append("💡 Примеры кода доступны в README")
    
    return ' | '.join(parts) if parts else "GitHub репозиторий"


# === Интеграция с API проекта ===

def update_project_in_api(project_id, updates, api_base='http://localhost:3001'):
    """Обновление проекта в API"""
    url = f'{api_base}/api/projects/{project_id}'
    try:
        response = requests.put(url, json=updates, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"API update error: {e}")
        return False


# === Основной скрипт ===

def fetch_all_projects():
    """Сбор информации по всем проектам"""
    api_base = 'http://localhost:3001'
    
    # Получение всех проектов
    response = requests.get(f'{api_base}/api/data', timeout=10)
    if response.status_code != 200:
        print("Не удалось получить данные из API")
        return
    
    data = response.json()
    projects = data.get('projects', [])
    
    print(f"Найдено проектов: {len(projects)}")
    
    for i, project in enumerate(projects):
        print(f"\n[{i+1}/{len(projects)}] {project['name']}")
        
        # Пропуск если уже есть описание
        if project.get('description') and len(project.get('description', '')) > 50:
            print("  ✓ Описание уже есть")
            continue
        
        # Сбор информации
        repo_info = get_github_repo_info(project['githubUrl'])
        
        if repo_info:
            print(f"  📊 Звёзды: {repo_info.get('stars', 0)}")
            print(f"  💻 Язык: {repo_info.get('language', 'N/A')}")
            
            # Генерация описания
            description = generate_description(repo_info)
            
            if description:
                # Обновление проекта
                updates = {
                    'description': description
                }
                
                # Если описания нет вообще
                if not project.get('description'):
                    success = update_project_in_api(project['id'], updates)
                    if success:
                        print("  ✓ Описание обновлено")
                    else:
                        print("  ✗ Ошибка обновления")
        else:
            print("  ✗ Не удалось получить информацию")


if __name__ == '__main__':
    print("🚀 GitHub Repo Info Fetcher")
    print("=" * 40)
    fetch_all_projects()
