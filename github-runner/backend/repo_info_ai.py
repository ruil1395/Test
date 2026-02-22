#!/usr/bin/env python3
"""
AI-powered скрипт для генерации описаний репозиториев
Использует анализ README, примеров кода, и генерирует описание на русском
"""

import requests
import re
import base64
from urllib.parse import quote

# === Шаблоны описаний по категориям ===

CATEGORY_TEMPLATES = {
    'osint': [
        "🔍 {tool_type} для OSINT расследований. {features}. Пример: `{example}`. Для поиска и анализа данных.",
        "🕵️‍♂️ {tool_type} для сбора информации. {features}. Использование: `{example}`. Подходит для разведки.",
    ],
    'security': [
        "🛡️ {tool_type} для аудита безопасности. {features}. Пример: `{example}`. Для пентестинга.",
        "🔒 {tool_type} для тестирования уязвимостей. {features}. Использование: `{example}`.",
    ],
    'network': [
        "🌐 {tool_type} для сетевого анализа. {features}. Пример: `{example}`. Для аудита сетей.",
        "📡 {tool_type} для работы с сетью. {features}. Использование: `{example}`.",
    ],
    'utils': [
        "🛠️ {tool_type} для разработчиков. {features}. Пример: `{example}`. Упрощает работу в CLI.",
        "⚡ {tool_type} утилита. {features}. Использование: `{example}`.",
    ],
    'dev': [
        "💻 {tool_type} для разработки. {features}. Пример: `{example}`. Для создания приложений.",
        "📝 {tool_type} инструмент. {features}. Использование: `{example}`.",
    ],
}

# === Ключевые слова для определения типа инструмента ===

TOOL_KEYWORDS = {
    'scanner': 'сканер',
    'crawler': 'краулер',
    'framework': 'фреймворк',
    'tool': 'инструмент',
    'library': 'библиотека',
    'cli': 'CLI утилита',
    'api': 'API',
    'platform': 'платформа',
    'manager': 'менеджер',
    'analyzer': 'анализатор',
    'finder': 'поисковик',
    'harvester': 'сборщик',
    'bruteforce': 'брутфорсер',
    'injector': 'инжектор',
}


# GitHub Token (опционально, для обхода rate limit)
# Создайте токен на https://github.com/settings/tokens
GITHUB_TOKEN = ''  # Вставьте ваш токен если есть


def get_github_readme(owner, repo):
    """Получение README с GitHub"""
    headers = {}
    if GITHUB_TOKEN:
        headers['Authorization'] = f'token {GITHUB_TOKEN}'
    
    # Пробуем разные ветки
    for branch in ['main', 'master', 'develop']:
        url = f'https://api.github.com/repos/{owner}/{repo}/readme?ref={branch}'
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                content = response.json().get('content', '')
                decoded = base64.b64decode(content).decode('utf-8', errors='ignore')
                return decoded
        except:
            continue
    return None


def extract_examples(readme):
    """Извлечение примеров использования из README"""
    examples = []
    
    # Поиск блоков кода
    code_blocks = re.findall(r'```(?:bash|shell|python|sh|console)?\n(.*?)```', readme, re.DOTALL)
    
    for block in code_blocks[:3]:  # Берём первые 3
        lines = block.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                # Очистка от промптов
                line = re.sub(r'^[\$>]\s*', '', line)
                if len(line) < 100 and len(line) > 5:
                    examples.append(line)
                    break
    
    return examples[:1] if examples else ['command ' + repo_name.lower()]


def determine_tool_type(readme, description):
    """Определение типа инструмента по ключевым словам"""
    text = (readme or '') + ' ' + (description or '')
    text = text.lower()
    
    for keyword, tool_type in TOOL_KEYWORDS.items():
        if keyword in text:
            return tool_type
    
    return 'инструмент'


def extract_features(readme, repo_info):
    """Извлечение ключевых особенностей"""
    features = []
    
    #Topics
    if repo_info.get('topics'):
        topics = repo_info['topics'][:3]
        features.extend(topics)
    
    # Поиск в README
    if readme:
        # Fast, quick, speed
        if re.search(r'\b(fast|quick|speed|fastest)\b', readme, re.I):
            features.append('быстрый')
        
        # Automatic
        if re.search(r'\b(auto|automatic)\b', readme, re.I):
            features.append('автоматический')
        
        # CLI
        if re.search(r'\b(cli|command.?line|terminal)\b', readme, re.I):
            features.append('CLI')
        
        # Python
        if re.search(r'\b(python|pip)\b', readme, re.I):
            features.append('Python')
    
    # Уникальные и не более 3
    seen = set()
    unique = []
    for f in features:
        if f.lower() not in seen:
            seen.add(f.lower())
            unique.append(f)
    
    return ', '.join(unique[:3]) if unique else 'многофункциональный'


def generate_russian_description(repo_name, repo_info, readme, category='utils'):
    """Генерация описания на русском языке"""
    
    # Определение типа инструмента
    tool_type = determine_tool_type(readme, repo_info.get('description'))
    
    # Извлечение примеров
    examples = extract_examples(readme) if readme else []
    example = examples[0] if examples else f'usage {repo_name}'
    
    # Особенности
    features = extract_features(readme, repo_info)
    
    # Выбор шаблона
    templates = CATEGORY_TEMPLATES.get(category, CATEGORY_TEMPLATES['utils'])
    template = templates[0]  # Берём первый шаблон
    
    # Генерация
    description = template.format(
        tool_type=tool_type.capitalize(),
        features=features.capitalize(),
        example=example
    )
    
    return description


def process_single_project(github_url, category='utils'):
    """Обработка одного проекта"""
    # Извлечение owner/repo
    match = re.search(r'github\.com/([^/]+/[^/]+)', github_url)
    if not match:
        return None
    
    repo_path = match.group(1).replace('.git', '')
    owner, repo = repo_path.split('/')
    
    print(f"\n📦 {repo_path}")
    
    # GitHub API с заголовками
    headers = {}
    if GITHUB_TOKEN:
        headers['Authorization'] = f'token {GITHUB_TOKEN}'
    
    api_url = f'https://api.github.com/repos/{owner}/{repo}'
    try:
        response = requests.get(api_url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"  ✗ GitHub API error: {response.status_code}")
            return None
        
        repo_info = response.json()
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return None
    
    # README
    readme = get_github_readme(owner, repo)
    if readme:
        print(f"  📄 README: {len(readme)} символов")
    
    # Генерация описания
    description = generate_russian_description(
        repo,
        repo_info,
        readme,
        category
    )
    
    print(f"  ✨ Описание: {description[:80]}...")
    
    return {
        'name': repo_info.get('name', repo),
        'description': description,
        'stars': repo_info.get('stargazers_count', 0),
        'language': repo_info.get('language', ''),
        'topics': repo_info.get('topics', []),
    }


def update_project(project_id, updates, api_base='http://localhost:3001'):
    """Обновление проекта в API"""
    url = f'{api_base}/api/projects/{project_id}'
    try:
        response = requests.put(url, json=updates, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"  ✗ API error: {e}")
        return False


def fetch_and_update_all():
    """Сбор и обновление всех проектов"""
    api_base = 'http://localhost:3001'
    
    # Получение всех проектов
    print("🚀 Запуск сбора информации...")
    response = requests.get(f'{api_base}/api/data', timeout=10)
    if response.status_code != 200:
        print("❌ Не удалось получить данные")
        return
    
    data = response.json()
    projects = data.get('projects', [])
    
    print(f"📊 Найдено проектов: {len(projects)}")
    
    updated = 0
    skipped = 0
    errors = 0
    
    for i, project in enumerate(projects):
        print(f"\n[{i+1}/{len(projects)}]")
        
        # Пропуск если хорошее описание уже есть
        desc = project.get('description', '')
        if desc and len(desc) > 80 and not desc.startswith(('🔍', '🛡️', '🌐', '🛠️', '💻', '🕵️', '📡', '⚡')):
            print(f"  ⏭️  {project['name']} - описание уже есть")
            skipped += 1
            continue
        
        # Обработка
        result = process_single_project(
            project['githubUrl'],
            project['categoryId']
        )
        
        if result:
            # Обновление
            success = update_project(project['id'], {'description': result['description']})
            if success:
                print(f"  ✓ Обновлено!")
                updated += 1
            else:
                errors += 1
        else:
            errors += 1
        
        # Rate limiting
        import time
        time.sleep(0.5)
    
    print(f"\n{'='*40}")
    print(f"✅ Готово: {updated} обновлено, {skipped} пропущено, {errors} ошибок")


if __name__ == '__main__':
    fetch_and_update_all()
