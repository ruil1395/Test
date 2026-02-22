#!/usr/bin/env python3
"""
Поиск и загрузка альтернативных файлов документации из GitHub репозиториев
"""

import requests
import base64
import json
import os
from urllib.parse import quote

# Загрузка токена
GITHUB_TOKEN = ''
env_file = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_file):
    with open(env_file, 'r') as f:
        for line in f:
            if line.startswith('GITHUB_TOKEN='):
                GITHUB_TOKEN = line.strip().split('=')[1].strip()
                break

HEADERS = {
    'Accept': 'application/vnd.github.v3+json',
    'User-Agent': 'DocFinder-App'
}

if GITHUB_TOKEN:
    HEADERS['Authorization'] = f'token {GITHUB_TOKEN}'

# Файлы для поиска (по приоритету)
DOC_FILES = [
    'README.md',
    'README.ru.md',
    'README_RU.md',
    'README-RU.md',
    'readme.md',
    'Readme.md',
    'DOCUMENTATION.md',
    'docs/README.md',
    'docs/index.md',
    'docs/getting-started.md',
    'docs/installation.md',
    'docs/usage.md',
    'INSTALL.md',
    'INSTALLATION.md',
    'USAGE.md',
    'GETTING_STARTED.md',
    'QUICKSTART.md',
    'TUTORIAL.md',
    'GUIDE.md',
    'CONTRIBUTING.md',
    'CONTRIBUTORS.md',
    'CHANGELOG.md',
    'HISTORY.md',
    'NEWS.md',
    'FEATURES.md',
    'DESCRIPTION.md',
    'OVERVIEW.md',
    'INTRODUCTION.md',
    'MANUAL.md',
    'WIKI.md',
    'FAQ.md',
]


def get_file_content(owner, repo, filepath, branch='main'):
    """Получение содержимого файла из GitHub"""
    url = f'https://api.github.com/repos/{owner}/{repo}/contents/{filepath}?ref={branch}'
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'content' in data:
                content = base64.b64decode(data['content']).decode('utf-8', errors='ignore')
                return content, filepath
        elif response.status_code == 404:
            # Пробуем master ветку
            if branch == 'main':
                return get_file_content(owner, repo, filepath, 'master')
    except Exception as e:
        pass
    
    return None, None


def get_repo_tree(owner, repo):
    """Получение дерева файлов репозитория"""
    url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1'
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('tree', [])
    except:
        # Пробуем master
        url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/master?recursive=1'
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get('tree', [])
        except:
            pass
    
    return []


def find_doc_files(owner, repo):
    """Поиск файлов документации в репозитории"""
    found_files = []
    
    # Получаем дерево файлов
    tree = get_repo_tree(owner, repo)
    
    if not tree:
        # Если не удалось получить дерево, пробуем стандартные файлы
        for filepath in DOC_FILES[:10]:
            content, path = get_file_content(owner, repo, filepath)
            if content:
                found_files.append({
                    'path': path,
                    'content': content,
                    'size': len(content),
                    'priority': 1
                })
                break
    else:
        # Ищем файлы документации в дереве
        for item in tree:
            path = item['path']
            file_type = item['type']
            
            if file_type != 'blob':
                continue
            
            # Проверяем совпадения
            for i, doc_file in enumerate(DOC_FILES):
                if path.lower() == doc_file.lower() or path.endswith('/' + doc_file.lower()):
                    content, _ = get_file_content(owner, repo, path)
                    if content:
                        found_files.append({
                            'path': path,
                            'content': content,
                            'size': len(content),
                            'priority': i
                        })
                    break
            
            # Также ищем .md файлы в docs/
            if path.startswith('docs/') and path.endswith('.md'):
                if not any(f['path'] == path for f in found_files):
                    content, _ = get_file_content(owner, repo, path)
                    if content:
                        found_files.append({
                            'path': path,
                            'content': content,
                            'size': len(content),
                            'priority': 100
                        })
    
    # Сортируем по приоритету
    found_files.sort(key=lambda x: x['priority'])
    
    return found_files


def combine_docs(found_files):
    """Комбинирование нескольких файлов документации"""
    if not found_files:
        return None
    
    if len(found_files) == 1:
        return found_files[0]['content']
    
    # Комбинируем файлы
    combined = "# 📚 Документация\n\n"
    combined += f"*Собрано из {len(found_files)} файлов: {', '.join(f['path'] for f in found_files)}*\n\n"
    combined += "---\n\n"
    
    for file_info in found_files[:3]:  # Берём максимум 3 файла
        combined += f"\n## 📄 {file_info['path']}\n\n"
        combined += file_info['content'][:5000]  # Ограничиваем размер
        combined += "\n\n---\n\n"
    
    return combined[:50000]  # Общий лимит


def process_project(github_url):
    """Обработка одного проекта"""
    import re
    
    match = re.search(r'github\.com/([^/]+/[^/]+)', github_url)
    if not match:
        return None
    
    repo_path = match.group(1).replace('.git', '')
    owner, repo = repo_path.split('/')
    
    print(f"  📦 {repo_path}")
    
    # Поиск файлов документации
    found_files = find_doc_files(owner, repo)
    
    if not found_files:
        print(f"    ❌ Документация не найдена")
        return None
    
    print(f"    ✅ Найдено файлов: {len(found_files)}")
    for f in found_files[:3]:
        print(f"       - {f['path']} ({f['size']} символов)")
    
    # Комбинирование
    combined = combine_docs(found_files)
    
    return {
        'repo': repo_path,
        'content': combined,
        'files': [f['path'] for f in found_files],
        'total_size': sum(f['size'] for f in found_files)
    }


def main():
    """Основная функция"""
    api_base = 'http://localhost:3001'
    
    print("🔍 DocFinder - Поиск документации в GitHub репозиториях")
    print("=" * 60)
    
    # Получаем все проекты
    print("\n📥 Загрузка списка проектов...")
    response = requests.get(f'{api_base}/api/data', timeout=10)
    if response.status_code != 200:
        print("❌ Не удалось получить данные")
        return
    
    data = response.json()
    projects = data.get('projects', [])
    print(f"✅ Найдено проектов: {len(projects)}")
    
    # Создаём директорию
    docs_dir = '/workspaces/Test/github-runner/found_docs'
    os.makedirs(docs_dir, exist_ok=True)
    
    # Обработка проектов
    results = []
    
    for i, project in enumerate(projects):
        print(f"\n[{i+1}/{len(projects)}] {project['name']}")
        
        result = process_project(project['githubUrl'])
        
        if result:
            # Сохранение
            safe_name = "".join(c for c in project['name'][:50] if c.isalnum() or c in ' -_').strip()
            filename = f"{project['id']}_{safe_name}.md"
            filepath = os.path.join(docs_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(result['content'])
            
            result['filename'] = filename
            results.append(result)
            
            # Rate limiting
            import time
            time.sleep(0.5)
    
    # Итоги
    print(f"\n{'='*60}")
    print(f"✅ Найдено документации: {len(results)}/{len(projects)}")
    print(f"📁 Папка: {docs_dir}")
    
    # Индекс
    index = []
    for i, (project, result) in enumerate(zip(projects, results)):
        if result:
            index.append({
                'id': project['id'],
                'name': project['name'],
                'files': result['files'],
                'size': result['total_size'],
                'filename': result['filename']
            })
    
    with open(os.path.join(docs_dir, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    
    print(f"📑 Индекс: index.json ({len(index)} записей)")


if __name__ == '__main__':
    main()
