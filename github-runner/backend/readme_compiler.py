#!/usr/bin/env python3
"""
README Compiler - Генерация описаний для репозиториев без README

Ищет информацию в альтернативных источниках:
- Другие markdown файлы (CONTRIBUTING, INSTALL, USAGE и т.д.)
- Файлы документации в docs/
- Package.json, setup.py, Cargo.toml и другие конфиги
- Исходный код (комментарии, docstrings)
- GitHub API (описание, темы, язык, README через API)
"""

import os
import json
import re
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# GitHub token (опционально, для обхода rate limit)
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', '')


class ReadmeCompiler:
    def __init__(self, cloned_projects_dir: str):
        self.cloned_projects_dir = Path(cloned_projects_dir)
        self.github_session = self._init_github_session()
        self.priority_files = [
            'README.md', 'readme.md', 'Readme.md',
            'README.rst', 'README.txt',
            'CONTRIBUTING.md', 'CONTRIBUTING.rst',
            'INSTALL.md', 'INSTALL.rst',
            'USAGE.md', 'USAGE.rst',
            'QUICKSTART.md', 'GETTING_STARTED.md',
            'docs/README.md', 'docs/index.md', 'docs/usage.md',
            'doc/README.md', 'doc/index.md',
            'wiki/Home.md', 'wiki/Installation.md',
        ]
        self.config_files = [
            'package.json', 'setup.py', 'setup.cfg', 'pyproject.toml',
            'Cargo.toml', 'pom.xml', 'build.gradle', 'go.mod',
            'composer.json', 'Gemfile', 'requirements.txt',
            'Makefile', 'CMakeLists.txt',
        ]
        self.code_extensions = ['.py', '.js', '.ts', '.go', '.rs', '.java', '.c', '.cpp', '.h']
    
    def _init_github_session(self):
        """Инициализировать сессию для GitHub API"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'README-Compiler/1.0'
        }
        if GITHUB_TOKEN:
            headers['Authorization'] = f'token {GITHUB_TOKEN}'
        return headers
    
    def github_request(self, url: str) -> Optional[dict]:
        """Выполнить запрос к GitHub API"""
        try:
            req = urllib.request.Request(url, headers=self.github_session)
            with urllib.request.urlopen(req, timeout=10) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"    ⚠️ 404: {url}")
            elif e.code == 403:
                print(f"    ⚠️ Rate limit (403): {url}")
            else:
                print(f"    ⚠️ HTTP {e.code}: {url}")
        except Exception as e:
            print(f"    ⚠️ Ошибка: {e}")
        return None
    
    def fetch_github_readme(self, github_url: str) -> Optional[str]:
        """Получить README через GitHub API"""
        # Парсинг GitHub URL
        # https://github.com/owner/repo -> owner/repo
        match = re.search(r'github\.com/([^/]+/[^/]+?)(?:\.git)?/?$', github_url)
        if not match:
            return None
        
        repo_path = match.group(1)
        api_url = f'https://api.github.com/repos/{repo_path}/readme'
        
        data = self.github_request(api_url)
        if data and 'content' in data:
            import base64
            try:
                content = base64.b64decode(data['content']).decode('utf-8')
                return content
            except:
                pass
        return None
    
    def fetch_github_info(self, github_url: str) -> Optional[dict]:
        """Получить информацию о репозитории через GitHub API"""
        match = re.search(r'github\.com/([^/]+/[^/]+?)(?:\.git)?/?$', github_url)
        if not match:
            return None
        
        repo_path = match.group(1)
        api_url = f'https://api.github.com/repos/{repo_path}'
        
        data = self.github_request(api_url)
        if data:
            return {
                'name': data.get('name', ''),
                'description': data.get('description', ''),
                'html_url': data.get('html_url', ''),
                'language': data.get('language', ''),
                'topics': data.get('topics', []),
                'stargazers_count': data.get('stargazers_count', 0),
                'forks_count': data.get('forks_count', 0),
                'homepage': data.get('homepage', ''),
                'license': data.get('license', {}).get('name', '') if data.get('license') else ''
            }
        return None

    def find_project_path(self, project_name: str) -> Optional[Path]:
        """Найти путь к проекту по имени"""
        for item in self.cloned_projects_dir.iterdir():
            if item.is_dir() and (project_name.lower() in item.name.lower() or item.name.lower() in project_name.lower()):
                return item
        return None

    def has_readme(self, project_path: Path) -> Tuple[bool, Optional[Path]]:
        """Проверить наличие README"""
        for readme_name in ['README.md', 'readme.md', 'Readme.md', 'README.rst', 'README.txt']:
            readme_path = project_path / readme_name
            if readme_path.exists():
                return True, readme_path
        return False, None

    def find_alternative_docs(self, project_path: Path) -> List[Path]:
        """Найти альтернативные файлы документации"""
        found_files = []
        
        # Поиск по приоритетным файлам
        for filename in self.priority_files:
            if '/' in filename:
                # Это путь в поддиректории
                parts = filename.split('/')
                dir_path = project_path / parts[0]
                if dir_path.exists():
                    file_path = dir_path / parts[1]
                    if file_path.exists() and file_path not in found_files:
                        found_files.append(file_path)
            else:
                file_path = project_path / filename
                if file_path.exists() and file_path not in found_files:
                    found_files.append(file_path)
        
        # Поиск всех .md файлов в docs/ директориях
        for docs_dir in ['docs', 'doc', 'documentation', 'wiki']:
            docs_path = project_path / docs_dir
            if docs_path.exists():
                for md_file in docs_path.glob('**/*.md'):
                    if md_file not in found_files:
                        found_files.append(md_file)
                for rst_file in docs_path.glob('**/*.rst'):
                    if rst_file not in found_files:
                        found_files.append(rst_file)
        
        return found_files

    def extract_from_config(self, project_path: Path) -> Dict[str, str]:
        """Извлечь информацию из файлов конфигурации"""
        info = {
            'name': '',
            'description': '',
            'keywords': [],
            'author': '',
            'license': '',
            'homepage': ''
        }
        
        # package.json
        pkg_json = project_path / 'package.json'
        if pkg_json.exists():
            try:
                with open(pkg_json, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    info['name'] = data.get('name', '')
                    info['description'] = data.get('description', '')
                    info['keywords'] = data.get('keywords', [])
                    info['author'] = data.get('author', '')
                    info['license'] = data.get('license', '')
                    info['homepage'] = data.get('homepage', '')
            except:
                pass
        
        # setup.py
        setup_py = project_path / 'setup.py'
        if setup_py.exists():
            try:
                with open(setup_py, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Поиск setup(name=..., description=..., ...)
                    name_match = re.search(r'name\s*=\s*[\'"]([^\'"]+)[\'"]', content)
                    desc_match = re.search(r'description\s*=\s*[\'"]([^\'"]+)[\'"]', content)
                    long_desc_match = re.search(r'long_description\s*=\s*[\'"]([^\'"]+)[\'"]', content)
                    author_match = re.search(r'author\s*=\s*[\'"]([^\'"]+)[\'"]', content)
                    
                    if name_match:
                        info['name'] = name_match.group(1)
                    if desc_match:
                        info['description'] = desc_match.group(1)
                    if long_desc_match and not info['description']:
                        info['description'] = long_desc_match.group(1)[:500]
                    if author_match:
                        info['author'] = author_match.group(1)
            except:
                pass
        
        # pyproject.toml
        pyproject = project_path / 'pyproject.toml'
        if pyproject.exists():
            try:
                with open(pyproject, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Простой парсинг TOML для основных полей
                    name_match = re.search(r'name\s*=\s*"([^"]+)"', content)
                    desc_match = re.search(r'description\s*=\s*"([^"]+)"', content)
                    if name_match:
                        info['name'] = name_match.group(1)
                    if desc_match:
                        info['description'] = desc_match.group(1)
            except:
                pass
        
        # Cargo.toml
        cargo = project_path / 'Cargo.toml'
        if cargo.exists():
            try:
                with open(cargo, 'r', encoding='utf-8') as f:
                    content = f.read()
                    name_match = re.search(r'name\s*=\s*"([^"]+)"', content)
                    desc_match = re.search(r'description\s*=\s*"([^"]+)"', content)
                    if name_match:
                        info['name'] = name_match.group(1)
                    if desc_match:
                        info['description'] = desc_match.group(1)
            except:
                pass
        
        return info

    def extract_from_code(self, project_path: Path, max_files: int = 10) -> str:
        """Извлечь описание из исходного кода (docstrings, комментарии)"""
        descriptions = []
        
        # Поиск основных файлов с кодом
        code_files = []
        for ext in self.code_extensions:
            code_files.extend(project_path.glob(f'**/*{ext}'))
        
        # Сортировка по приоритету (главные файлы первыми)
        priority_names = ['main', 'app', 'index', 'cli', '__main__', 'core']
        def sort_key(p):
            name = p.name.lower()
            for i, pn in enumerate(priority_names):
                if pn in name:
                    return i
            return len(priority_names)
        
        code_files.sort(key=sort_key)
        
        for file_path in code_files[:max_files]:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(5000)  # Первые 5KB
                    
                    # Python docstrings
                    if file_path.suffix == '.py':
                        docstring_match = re.search(r'^[\'"]{3}([^\'"]+?)[\'"]{3}', content, re.DOTALL)
                        if docstring_match:
                            desc = docstring_match.group(1).strip().split('\n')[0]
                            if len(desc) > 20:
                                descriptions.append(desc)
                    
                    # JSDoc комментарии
                    elif file_path.suffix in ['.js', '.ts']:
                        jsdoc_match = re.search(r'/\*\*\s*\n\s*\*\s*([^*]+?)\n', content)
                        if jsdoc_match:
                            desc = jsdoc_match.group(1).strip()
                            if len(desc) > 20:
                                descriptions.append(desc)
                    
                    # Go package comments
                    elif file_path.suffix == '.go':
                        go_match = re.search(r'package\s+\w+\s*\n\s*//+\s*(.+)', content)
                        if go_match:
                            desc = go_match.group(1).strip()
                            if len(desc) > 20:
                                descriptions.append(desc)
                    
                    # Rust doc comments
                    elif file_path.suffix == '.rs':
                        rust_match = re.search(r'//!\s*(.+)', content)
                        if rust_match:
                            desc = rust_match.group(1).strip()
                            if len(desc) > 20:
                                descriptions.append(desc)
                
                if descriptions:
                    break  # Достаточно одной хорошей описания
                    
            except Exception as e:
                continue
        
        return ' '.join(descriptions) if descriptions else ''

    def read_file_content(self, file_path: Path) -> str:
        """Прочитать содержимое файла"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except:
            return ''

    def extract_description_from_markdown(self, content: str) -> str:
        """Извлечь основное описание из markdown"""
        if not content:
            return ''
        
        lines = content.split('\n')
        description_parts = []
        
        # Поиск после заголовка
        found_header = False
        for line in lines:
            stripped = line.strip()
            
            # Пропуск заголовков
            if stripped.startswith('#'):
                found_header = True
                continue
            
            # Пропуск пустых строк до заголовка
            if not found_header and not stripped:
                continue
            
            # Сбор описания после заголовка
            if found_header:
                if not stripped:
                    if description_parts:
                        break  # Конец первого абзаца
                    continue
                
                # Пропуск изображений, бейджей
                if stripped.startswith('![') or stripped.startswith('[!'):
                    continue
                
                description_parts.append(stripped)
                
                # Достаточно 2-3 предложений
                if len(' '.join(description_parts)) > 200:
                    break
        
        return ' '.join(description_parts)

    def extract_keywords(self, content: str, config_info: Dict) -> List[str]:
        """Извлечь ключевые слова"""
        keywords = set()
        
        # Из config
        if config_info.get('keywords'):
            keywords.update(config_info['keywords'])
        
        # Из содержимого (частые слова)
        words = re.findall(r'\b[a-zA-Z]{4,}\b', content.lower())
        common_tech_words = {
            'python', 'javascript', 'typescript', 'rust', 'golang', 'java',
            'security', 'tool', 'framework', 'library', 'cli', 'api',
            'scanner', 'analyzer', 'monitor', 'manager', 'viewer',
            'search', 'find', 'hack', 'pentest', 'osint', 'network'
        }
        
        for word in words[:500]:  # Первые 500 слов
            if word in common_tech_words:
                keywords.add(word)
        
        return list(keywords)[:10]

    def compile_readme(self, project_name: str, github_url: str = '') -> Dict:
        """Скомпилировать README для проекта"""
        result = {
            'project_name': project_name,
            'github_url': github_url,
            'has_original_readme': False,
            'compiled': False,
            'description': '',
            'content': '',
            'sources': [],
            'keywords': [],
            'config_info': {},
            'github_api_used': False
        }
        
        # Попытка получить README через GitHub API
        if github_url:
            print(f"  📡 Запрос к GitHub API...")
            api_readme = self.fetch_github_readme(github_url)
            if api_readme:
                result['has_original_readme'] = True
                result['github_api_used'] = True
                result['description'] = self.extract_description_from_markdown(api_readme)[:300]
                result['content'] = api_readme
                result['sources'].append('GitHub API')
                result['compiled'] = True
                
                # Получение доп. информации
                api_info = self.fetch_github_info(github_url)
                if api_info:
                    result['config_info'] = api_info
                    result['keywords'] = api_info.get('topics', [])
                
                print(f"  ✅ Получено через API")
                return result
        
        # Поиск проекта локально
        project_path = self.find_project_path(project_name)
        if project_path:
            # Проверка наличия README
            has_readme, readme_path = self.has_readme(project_path)
            if has_readme:
                result['has_original_readme'] = True
                content = self.read_file_content(readme_path)
                description = self.extract_description_from_markdown(content)
                result['description'] = description[:300] if description else ''
                result['content'] = content
                result['sources'].append(str(readme_path))
                result['compiled'] = True
                return result
            
            # Поиск альтернативной документации
            alt_docs = self.find_alternative_docs(project_path)
            
            # Извлечение из конфигов
            config_info = self.extract_from_config(project_path)
            result['config_info'] = config_info
            
            # Сбор содержимого из всех источников
            all_content = []
            for doc_path in alt_docs:
                content = self.read_file_content(doc_path)
                if content:
                    all_content.append(f"\n\n---\n\n# {doc_path.name}\n\n{content}")
                    result['sources'].append(str(doc_path))
            
            # Извлечение из кода если нет документации
            if not all_content:
                code_desc = self.extract_from_code(project_path)
                if code_desc:
                    all_content.append(f"\n\n# Описание из кода\n\n{code_desc}")
                    result['sources'].append('source_code')
            
            # Компиляция
            if all_content or config_info.get('description'):
                # Основное описание
                if config_info.get('description'):
                    result['description'] = config_info['description'][:300]
                elif all_content:
                    first_doc = self.read_file_content(Path(alt_docs[0]))
                    result['description'] = self.extract_description_from_markdown(first_doc)[:300]
                
                # Ключевые слова
                combined_content = ' '.join(all_content)
                result['keywords'] = self.extract_keywords(combined_content, config_info)
                
                # Полный контент
                result['content'] = f"# {project_name}\n\n"
                if config_info.get('description'):
                    result['content'] += f"> {config_info['description']}\n\n"
                if config_info.get('keywords'):
                    result['content'] += f"**Keywords:** {', '.join(config_info['keywords'])}\n\n"
                result['content'] += '\n'.join(all_content)
                
                result['compiled'] = True
            else:
                result['description'] = '⚠️ Не удалось найти документацию'
        else:
            result['description'] = '❌ Проект не найден локально и не получен через API'
        
        return result

    def process_all_projects(self, projects_json_path: str) -> List[Dict]:
        """Обработать все проекты из JSON файла"""
        with open(projects_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        results = []
        projects = data.get('projects', [])
        
        print(f"📦 Найдено проектов: {len(projects)}")
        
        for i, project in enumerate(projects, 1):
            name = project.get('name', '')
            github_url = project.get('githubUrl', '')
            
            print(f"\n[{i}/{len(projects)}] Обработка: {name}")
            
            result = self.compile_readme(name, github_url)
            results.append(result)
            
            status = "✅" if result['compiled'] else "❌"
            has_orig = " (оригинал)" if result['has_original_readme'] else ""
            print(f"  {status}{has_orig} {result['description'][:80]}...")
        
        return results

    def save_results(self, results: List[Dict], output_path: str):
        """Сохранить результаты"""
        # Отдельно скомпилированные README
        compiled_dir = Path(output_path) / 'compiled_readmes'
        compiled_dir.mkdir(parents=True, exist_ok=True)
        
        for result in results:
            if result['compiled'] and not result['has_original_readme']:
                filename = f"{result['project_name'].replace('/', '_')}.md"
                filepath = compiled_dir / filename
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(result['content'])
                print(f"  💾 Сохранено: {filepath}")
        
        # JSON с метаданными
        json_path = Path(output_path) / 'compiled_readmes_meta.json'
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n📊 Метаданные сохранены: {json_path}")


def main():
    import sys
    
    cloned_projects_dir = '/workspaces/Test/github-runner/cloned_projects'
    projects_json = '/workspaces/Test/github-runner/data/projects.json'
    output_dir = '/workspaces/Test/github-runner/generated_readmes'
    
    print("🚀 README Compiler")
    print("=" * 50)
    if GITHUB_TOKEN:
        print("✅ GitHub token найден (rate limit: 5000/час)")
    else:
        print("⚠️ GitHub token не найден (rate limit: 60/час)")
        print("   Установите GITHUB_TOKEN для увеличения лимита")
    print()
    
    compiler = ReadmeCompiler(cloned_projects_dir)
    results = compiler.process_all_projects(projects_json)
    compiler.save_results(results, output_dir)
    
    # Статистика
    total = len(results)
    compiled = sum(1 for r in results if r['compiled'] and not r['has_original_readme'])
    has_original = sum(1 for r in results if r['has_original_readme'])
    github_api = sum(1 for r in results if r.get('github_api_used', False))
    failed = sum(1 for r in results if not r['compiled'])
    
    print("\n" + "=" * 50)
    print("📈 Статистика:")
    print(f"  Всего проектов: {total}")
    print(f"  С оригинальным README: {has_original}")
    print(f"    ├─ Через GitHub API: {github_api}")
    print(f"    └─ Локально: {has_original - github_api}")
    print(f"  Скомпилировано из др. файлов: {compiled}")
    print(f"  Не удалось: {failed}")


if __name__ == '__main__':
    main()
