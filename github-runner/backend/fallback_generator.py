#!/usr/bin/env python3
"""
Fallback Generator - Генерация описаний для проектов без README

Для проектов у которых нет README даже на GitHub,
этот скрипт создаёт базовое описание на основе:
- Описания репозитория
- Тем (topics)
- Языка программирования
- Звёзд и форков
- Домашней страницы
"""

import os
import json
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, List, Optional

GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', '')


class FallbackGenerator:
    def __init__(self):
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'Fallback-Generator/1.0'
        }
        if GITHUB_TOKEN:
            self.headers['Authorization'] = f'token {GITHUB_TOKEN}'
    
    def github_request(self, url: str) -> Optional[dict]:
        """Выполнить запрос к GitHub API"""
        try:
            req = urllib.request.Request(url, headers=self.headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            print(f"  ⚠️ Ошибка: {e}")
        return None
    
    def fetch_repo_info(self, github_url: str) -> Optional[dict]:
        """Получить информацию о репозитории"""
        import re
        match = re.search(r'github\.com/([^/]+/[^/]+?)(?:\.git)?/?$', github_url)
        if not match:
            return None
        
        repo_path = match.group(1)
        api_url = f'https://api.github.com/repos/{repo_path}'
        
        data = self.github_request(api_url)
        if data:
            return {
                'full_name': data.get('full_name', ''),
                'name': data.get('name', ''),
                'description': data.get('description', ''),
                'html_url': data.get('html_url', ''),
                'language': data.get('language', ''),
                'topics': data.get('topics', []),
                'stargazers_count': data.get('stargazers_count', 0),
                'forks_count': data.get('forks_count', 0),
                'subscribers_count': data.get('subscribers_count', 0),
                'homepage': data.get('homepage', ''),
                'license': data.get('license', {}).get('name', '') if data.get('license') else '',
                'created_at': data.get('created_at', ''),
                'updated_at': data.get('updated_at', ''),
                'open_issues': data.get('open_issues_count', 0),
                'default_branch': data.get('default_branch', 'main')
            }
        return None
    
    def generate_readme(self, repo_info: dict, project_name: str) -> str:
        """Сгенерировать README на основе метаданных"""
        readme = f"# {project_name}\n\n"
        
        # Описание
        if repo_info.get('description'):
            readme += f"> {repo_info['description']}\n\n"
        
        # Бейджи
        badges = []
        if repo_info.get('language'):
            badges.append(f"![Language](https://img.shields.io/github/languages/top/{repo_info['full_name']})")
        if repo_info.get('stargazers_count', 0) > 0:
            badges.append(f"![Stars](https://img.shields.io/github/stars/{repo_info['full_name']})")
        if repo_info.get('forks_count', 0) > 0:
            badges.append(f"![Forks](https://img.shields.io/github/forks/{repo_info['full_name']})")
        if repo_info.get('license'):
            badges.append(f"![License](https://img.shields.io/github/license/{repo_info['full_name']})")
        
        if badges:
            readme += ' '.join(badges) + '\n\n'
        
        # Основная информация
        readme += "## 📊 Информация о проекте\n\n"
        readme += f"- **Репозиторий:** [{repo_info['full_name']}]({repo_info['html_url']})\n"
        
        if repo_info.get('language'):
            readme += f"- **Язык:** {repo_info['language']}\n"
        
        if repo_info.get('topics'):
            readme += f"- **Темы:** {', '.join(repo_info['topics'])}\n"
        
        readme += f"- **Звёзд:** {repo_info['stargazers_count']:,}\n"
        readme += f"- **Форков:** {repo_info['forks_count']:,}\n"
        
        if repo_info.get('homepage'):
            readme += f"- **Сайт:** {repo_info['homepage']}\n"
        
        if repo_info.get('license'):
            readme += f"- **Лицензия:** {repo_info['license']}\n"
        
        readme += f"- **Ветка:** {repo_info['default_branch']}\n\n"
        
        # Ссылки
        readme += "## 🔗 Ссылки\n\n"
        readme += f"- [GitHub]({repo_info['html_url']})\n"
        
        if repo_info.get('homepage'):
            readme += f"- [Официальный сайт]({repo_info['homepage']})\n"
        
        readme += f"- [Issues]({repo_info['html_url']}/issues)\n"
        readme += f"- [Pull Requests]({repo_info['html_url']}/pulls)\n\n"
        
        # Клонирование
        readme += "## 📥 Установка\n\n"
        readme += f"```bash\ngit clone {repo_info['html_url']}.git\n"
        readme += f"cd {repo_info['name']}\n```\n\n"
        
        # Примечание
        readme += "---\n\n"
        readme += "> ⚠️ **Примечание:** Этот README был сгенерирован автоматически, "
        readme += "так как оригинальный README отсутствует в репозитории.\n"
        readme += "> Для получения дополнительной информации посетите [GitHub репозиторий]"
        readme += f"({repo_info['html_url']}).\n"
        
        return readme
    
    def process_failed_projects(self, projects_json_path: str, output_dir: str):
        """Обработать проекты, которые не удалось обработать ранее"""
        with open(projects_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        output_path = Path(output_dir) / 'fallback_readmes'
        output_path.mkdir(parents=True, exist_ok=True)
        
        projects = data.get('projects', [])
        failed_projects = [
            'OSINT Framework',
            'DefectDojo - Управление уязвимостями',
            'masscan',
            'Telethon',
            'PVS-Studio'
        ]
        
        results = []
        
        for project in projects:
            name = project.get('name', '')
            if name not in failed_projects:
                continue
            
            github_url = project.get('githubUrl', '')
            print(f"\n📝 Обработка: {name}")
            
            if not github_url:
                print(f"  ❌ Нет GitHub URL")
                results.append({
                    'project_name': name,
                    'success': False,
                    'reason': 'Нет GitHub URL'
                })
                continue
            
            repo_info = self.fetch_repo_info(github_url)
            if not repo_info:
                print(f"  ❌ Не удалось получить информацию")
                results.append({
                    'project_name': name,
                    'success': False,
                    'reason': 'Не удалось получить данные из GitHub API'
                })
                continue
            
            # Генерация README
            readme_content = self.generate_readme(repo_info, name)
            
            # Сохранение
            filename = f"{name.replace('/', '_')}.md"
            filepath = output_path / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(readme_content)
            
            print(f"  ✅ Сохранено: {filepath}")
            print(f"  📊 {repo_info['stargazers_count']:,} звёзд, {repo_info.get('language', 'N/A')}")
            
            results.append({
                'project_name': name,
                'success': True,
                'file': str(filepath),
                'github_info': repo_info
            })
        
        # Сохранение метаданных
        meta_path = output_path / 'fallback_meta.json'
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 Метаданные: {meta_path}")
        
        # Статистика
        success = sum(1 for r in results if r.get('success', False))
        print(f"\n✅ Успешно: {success}/{len(results)}")


def main():
    projects_json = '/workspaces/Test/github-runner/data/projects.json'
    output_dir = '/workspaces/Test/github-runner/generated_readmes'
    
    print("🔄 Fallback Generator")
    print("=" * 50)
    
    generator = FallbackGenerator()
    generator.process_failed_projects(projects_json, output_dir)


if __name__ == '__main__':
    main()
