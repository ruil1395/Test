#!/usr/bin/env python3
"""
Скрипт для поиска YouTube туториалов и видео по репозиториям
"""

import requests
from urllib.parse import quote
import json
import re


def search_youtube_invidious(query, limit=5):
    """
    Поиск видео через Invidious API (без API key)
    https://api.invidious.io/
    """
    instances = [
        'https://inv.tux.pizza',
        'https://invidious.io.lol',
        'https://yt.artemislena.eu',
    ]
    
    results = []
    
    for instance in instances:
        try:
            url = f'{instance}/api/v1/search?q={quote(query)}&type=video&limit={limit}'
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                for video in data[:limit]:
                    results.append({
                        'title': video.get('title', 'Unknown'),
                        'videoId': video.get('videoId', ''),
                        'author': video.get('author', ''),
                        'duration': video.get('lengthSeconds', 0),
                        'views': video.get('viewCount', 0),
                        'published': video.get('publishedText', ''),
                        'url': f'https://youtube.com/watch?v={video.get("videoId")}',
                        'thumbnail': f'https://img.youtube.com/vi/{video.get("videoId")}/hqdefault.jpg'
                    })
                
                if results:
                    break
                    
        except Exception as e:
            continue
    
    return results


def search_youtube_data_api(query, api_key, limit=5):
    """
    Поиск через официальный YouTube Data API v3
    Требуется API key от Google Cloud
    """
    url = 'https://www.googleapis.com/youtube/v3/search'
    params = {
        'part': 'snippet',
        'q': query,
        'type': 'video',
        'maxResults': limit,
        'key': api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            results = []
            
            for item in data.get('items', []):
                snippet = item.get('snippet', {})
                results.append({
                    'title': snippet.get('title', ''),
                    'videoId': item.get('id', {}).get('videoId', ''),
                    'channel': snippet.get('channelTitle', ''),
                    'published': snippet.get('publishedAt', ''),
                    'description': snippet.get('description', '')[:200],
                    'url': f'https://youtube.com/watch?v={item["id"]["videoId"]}'
                })
            
            return results
    except Exception as e:
        print(f"YouTube API error: {e}")
    
    return []


def search_russian_tutorials(repo_name):
    """Поиск русскоязычных туториалов"""
    queries = [
        f'{repo_name} обзор на русском',
        f'{repo_name} tutorial russian',
        f'{repo_name} как использовать',
        f'{repo_name} установка настройка',
    ]
    
    all_results = []
    
    for query in queries:
        results = search_youtube_invidious(query, limit=3)
        all_results.extend(results)
    
    # Удаление дубликатов
    seen = set()
    unique = []
    for r in all_results:
        if r['videoId'] not in seen:
            seen.add(r['videoId'])
            unique.append(r)
    
    return unique[:10]


def format_duration(seconds):
    """Форматирование длительности"""
    minutes = seconds // 60
    secs = seconds % 60
    if minutes > 60:
        hours = minutes // 60
        minutes = minutes % 60
        return f'{hours}:{minutes:02d}:{secs:02d}'
    return f'{minutes}:{secs:02d}'


def print_results(repo_name, results):
    """Красивый вывод результатов"""
    print(f"\n📺 YouTube туториалы для '{repo_name}':")
    print('=' * 60)
    
    if not results:
        print('  Видео не найдено')
        return
    
    for i, video in enumerate(results, 1):
        print(f'\n{i}. {video["title"]}')
        print(f'   📺 Канал: {video.get("author", video.get("channel", "Unknown"))}')
        
        if video.get('duration'):
            print(f'   ⏱️  Длительность: {format_duration(video["duration"])}')
        
        if video.get('views'):
            views = video['views']
            if views > 1000000:
                print(f'   👁️  Просмотров: {views/1000000:.1f}M')
            elif views > 1000:
                print(f'   👁️  Просмотров: {views/1000:.1f}K')
            else:
                print(f'   👁️  Просмотров: {views}')
        
        if video.get('published'):
            print(f'   📅 Опубликовано: {video["published"]}')
        
        print(f'   🔗 {video["url"]}')


def add_to_project_api(project_id, videos, api_base='http://localhost:3001'):
    """Добавление видео к проекту (в будущее поле)"""
    # Пока просто выводим
    print(f'\n💾 Видео для проекта {project_id}:')
    for video in videos[:3]:
        print(f'   - {video["title"]}')
        print(f'     {video["url"]}')


def main():
    """Тестовый запуск"""
    print('🎬 YouTube Tutorial Finder')
    print('=' * 40)
    
    # Тестовые запросы
    test_repos = [
        'sherlock osint',
        'nmap tutorial',
        'sqlmap как использовать',
    ]
    
    for repo in test_repos:
        results = search_russian_tutorials(repo)
        print_results(repo, results)
        
        import time
        time.sleep(1)  # Rate limiting


if __name__ == '__main__':
    main()
