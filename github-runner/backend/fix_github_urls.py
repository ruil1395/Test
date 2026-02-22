#!/usr/bin/env python3
"""Исправление GitHub URL для проектов"""

import json

# Исправления URL
fixes = {
    'DefectDojo - Управление уязвимостями': 'https://github.com/DefectDojo/django-DefectDojo',
    'masscan': 'https://github.com/robertdavidgraham/masscan',
    'OSINT Framework': 'https://github.com/lockfale/OSINT-Framework',
    'Telethon': 'https://github.com/LonamiWebs/Telethon',
    'PVS-Studio': 'https://github.com/viva64/pvs-studio'
}

projects_json = '/workspaces/Test/github-runner/data/projects.json'

with open(projects_json, 'r', encoding='utf-8') as f:
    data = json.load(f)

updated = 0
for project in data['projects']:
    name = project['name']
    if name in fixes:
        old_url = project['githubUrl']
        new_url = fixes[name]
        project['githubUrl'] = new_url
        project['cloneUrl'] = f'{new_url}.git'
        print(f"✅ {name}:")
        print(f"   Было: {old_url}")
        print(f"   Стало: {new_url}")
        updated += 1

if updated:
    with open(projects_json, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\n📝 Обновлено {updated} проектов")
else:
    print("\n❌ Ничего не обновлено")
