#!/usr/bin/env python3
"""
Быстрый генератор ссылок на YouTube туториалы
Без API запросов - просто генерирует поисковые запросы
"""

import requests
from urllib.parse import quote
import json
import re


def generate_youtube_links(repo_name):
    """Генерация ссылок на YouTube поиск"""
    
    queries = [
        f'{repo_name} tutorial',
        f'{repo_name} обзор',
        f'{repo_name} как использовать',
        f'{repo_name} установка',
        f'{repo_name} review',
    ]
    
    links = []
    for query in queries:
        url = f'https://www.youtube.com/results?search_query={quote(query)}'
        links.append({
            'query': query,
            'url': url
        })
    
    return links


def generate_google_links(repo_name):
    """Генерация ссылок на Google поиск"""
    
    queries = [
        f'{repo_name} documentation',
        f'{repo_name} usage examples',
        f'{repo_name} tutorial russian',
        f'{repo_name} github awesome',
    ]
    
    links = []
    for query in queries:
        url = f'https://www.google.com/search?q={quote(query)}'
        links.append({
            'query': query,
            'url': url
        })
    
    return links


def add_resource_links_to_project(project_id, links, api_base='http://localhost:3001'):
    """Добавление ссылок к проекту (пока просто вывод)"""
    print(f"\n📎 Ресурсы для {project_id}:")
    for link in links:
        print(f"   🔗 {link['query']}: {link['url']}")


def process_all_projects():
    """Обработка всех проектов"""
    api_base = 'http://localhost:3001'
    
    # Получение всех проектов
    print("🔗 Генерация ссылок на ресурсы...")
    response = requests.get(f'{api_base}/api/data', timeout=10)
    if response.status_code != 200:
        print("❌ Не удалось получить данные")
        return
    
    data = response.json()
    projects = data.get('projects', [])
    
    print(f"📊 Найдено проектов: {len(projects)}")
    
    # Генерируем ссылки для первых 10 проектов для примера
    for i, project in enumerate(projects[:10]):
        print(f"\n[{i+1}] {project['name']}")
        
        # YouTube
        yt_links = generate_youtube_links(project['name'])
        print(f"   📺 YouTube:")
        for link in yt_links[:2]:
            print(f"      {link['query']}: {link['url'][:80]}...")
        
        # Google
        google_links = generate_google_links(project['name'])
        print(f"   🔍 Google:")
        for link in google_links[:2]:
            print(f"      {link['query']}: {link['url'][:80]}...")


def create_resources_file():
    """Создание файла со всеми ресурсами"""
    api_base = 'http://localhost:3001'
    
    response = requests.get(f'{api_base}/api/data', timeout=10)
    if response.status_code != 200:
        return
    
    data = response.json()
    projects = data.get('projects', [])
    
    resources = {}
    
    for project in projects:
        name = project['name']
        resources[name] = {
            'youtube': generate_youtube_links(name),
            'google': generate_google_links(name),
            'github': project.get('githubUrl', '')
        }
    
    # Сохранение в файл
    with open('/workspaces/Test/github-runner/data/project_resources.json', 'w', encoding='utf-8') as f:
        json.dump(resources, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Ресурсы сохранены в data/project_resources.json")
    print(f"   Всего проектов: {len(resources)}")


if __name__ == '__main__':
    print("🔗 Project Resources Link Generator")
    print("=" * 40)
    
    # Пример для нескольких проектов
    process_all_projects()
    
    # Создание файла со всеми ресурсами
    print("\n")
    create_resources_file()
