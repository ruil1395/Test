const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const fs = require('fs');
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const fetch = require('node-fetch');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3001;
const DATA_FILE = path.join(__dirname, '../data/projects.json');
const GITHUB_TOKEN = process.env.GITHUB_TOKEN || '';

// Middleware
app.use(cors({
    origin: '*',
    methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
    allowedHeaders: ['Content-Type', 'Authorization']
}));
app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, '../frontend/build')));

// Инициализация файла данных
if (!fs.existsSync(DATA_FILE)) {
    const initialData = {
        categories: [
            { id: 'osint', name: 'OSINT', icon: '🔍' },
            { id: 'security', name: 'Безопасность', icon: '🔒' },
            { id: 'network', name: 'Сеть', icon: '🌐' },
            { id: 'utils', name: 'Утилиты', icon: '🛠️' },
            { id: 'dev', name: 'Разработка', icon: '💻' }
        ],
        projects: []
    };
    fs.writeFileSync(DATA_FILE, JSON.stringify(initialData, null, 2));
}

// Helper функции
function readData() {
    return JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
}

function writeData(data) {
    fs.writeFileSync(DATA_FILE, JSON.stringify(data, null, 2));
}

// API Routes

// Получить все категории и проекты
app.get('/api/data', (req, res) => {
    try {
        const data = readData();
        res.json(data);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Добавить проект
app.post('/api/projects', async (req, res) => {
    try {
        const { githubUrl, categoryId, customName } = req.body;
        
        if (!githubUrl) {
            return res.status(400).json({ error: 'GitHub URL обязателен' });
        }

        // Парсинг GitHub URL
        const match = githubUrl.match(/github\.com[:/]([^/]+)\/([^/]+?)(?:\.git)?$/);
        if (!match) {
            return res.status(400).json({ error: 'Неверный формат GitHub URL' });
        }

        const [, owner, repo] = match;
        const repoName = repo.replace('.git', '');

        // Получение информации о репозитории
        let repoInfo = {
            name: customName || repoName,
            description: '',
            stars: 0,
            language: '',
            cloneUrl: `https://github.com/${owner}/${repoName}.git`
        };

        try {
            const response = await fetch(`https://api.github.com/repos/${owner}/${repoName}`, {
                headers: { 'User-Agent': 'GitHub-Runner-App' }
            });
            if (response.ok) {
                const data = await response.json();
                repoInfo = {
                    name: customName || data.name,
                    description: data.description || '',
                    stars: data.stargazers_count || 0,
                    language: data.language || '',
                    cloneUrl: data.clone_url || repoInfo.cloneUrl
                };
            }
        } catch (e) {
            console.log('Не удалось получить данные репозитория:', e.message);
        }

        const data = readData();
        const newProject = {
            id: uuidv4(),
            ...repoInfo,
            categoryId: categoryId || 'utils',
            githubUrl: `https://github.com/${owner}/${repoName}`,
            localPath: '',
            status: 'not_cloned',
            createdAt: new Date().toISOString()
        };

        data.projects.push(newProject);
        writeData(data);

        res.json(newProject);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Удалить проект
app.delete('/api/projects/:id', (req, res) => {
    try {
        const { id } = req.params;
        const data = readData();
        data.projects = data.projects.filter(p => p.id !== id);
        writeData(data);
        res.json({ success: true });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Обновить проект
app.put('/api/projects/:id', (req, res) => {
    try {
        const { id } = req.params;
        const updates = req.body;
        const data = readData();
        
        const index = data.projects.findIndex(p => p.id === id);
        if (index === -1) {
            return res.status(404).json({ error: 'Проект не найден' });
        }

        data.projects[index] = { ...data.projects[index], ...updates };
        writeData(data);
        res.json(data.projects[index]);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Клонировать репозиторий
app.post('/api/projects/:id/clone', (req, res) => {
    try {
        const { id } = req.params;
        const data = readData();
        const project = data.projects.find(p => p.id === id);
        
        if (!project) {
            return res.status(404).json({ error: 'Проект не найден' });
        }

        const clonePath = path.join(__dirname, `../cloned_projects/${project.name}`);
        project.localPath = clonePath;
        project.status = 'cloning';
        writeData(data);

        // Запуск процесса клонирования
        const { exec } = require('child_process');
        const gitClone = exec(`git clone ${project.cloneUrl} "${clonePath}"`);

        gitClone.on('close', (code) => {
            const updatedData = readData();
            const updatedProject = updatedData.projects.find(p => p.id === id);
            if (updatedProject) {
                updatedProject.status = code === 0 ? 'ready' : 'error';
                writeData(updatedData);
            }
        });

        res.json({ message: 'Клонирование начато', project });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Запустить проект
app.post('/api/projects/:id/run', (req, res) => {
    try {
        const { id } = req.params;
        const { command, args } = req.body;
        const data = readData();
        const project = data.projects.find(p => p.id === id);
        
        if (!project) {
            return res.status(404).json({ error: 'Проект не найден' });
        }

        if (!project.localPath || project.status !== 'ready') {
            return res.status(400).json({ error: 'Проект не готов к запуску' });
        }

        const { spawn } = require('child_process');
        const runCommand = command || 'python3' || 'node';
        const runArgs = args || [];

        const child = spawn(runCommand, runArgs, {
            cwd: project.localPath,
            stdio: ['ignore', 'pipe', 'pipe']
        });

        let output = '';
        child.stdout.on('data', (data) => {
            output += data.toString();
        });
        child.stderr.on('data', (data) => {
            output += data.toString();
        });

        child.on('close', (code) => {
            const updatedData = readData();
            const updatedProject = updatedData.projects.find(p => p.id === id);
            if (updatedProject) {
                updatedProject.lastOutput = output;
                updatedProject.lastRunCode = code;
                writeData(updatedData);
            }
        });

        res.json({ 
            message: 'Приложение запущено', 
            pid: child.pid,
            project 
        });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Получить вывод проекта
app.get('/api/projects/:id/output', (req, res) => {
    try {
        const { id } = req.params;
        const data = readData();
        const project = data.projects.find(p => p.id === id);
        
        if (!project) {
            return res.status(404).json({ error: 'Проект не найден' });
        }

        res.json({ 
            output: project.lastOutput || '',
            lastRunCode: project.lastRunCode
        });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Получить README проекта
app.get('/api/projects/:id/readme', async (req, res) => {
    try {
        const { id } = req.params;
        const data = readData();
        const project = data.projects.find(p => p.id === id);

        if (!project) {
            return res.status(404).json({ error: 'Проект не найден' });
        }

        // Путь к русскому README
        const readmeDir = path.join(__dirname, '..', 'generated_readmes', 'readmes_ru');
        const readmePath = path.join(readmeDir, `${project.name}.md`);
        
        // Проверяем наличие русского README
        const fs = require('fs');
        if (fs.existsSync(readmePath)) {
            // Загружаем русский README из файла
            const content = fs.readFileSync(readmePath, 'utf-8');
            
            // Конвертация Markdown в HTML
            const marked = require('marked');
            marked.setOptions({
                gfm: true,
                breaks: true,
                headerIds: true
            });
            
            let html = marked.parse(content);
            
            // Исправление путей к изображениям (для GitHub)
            const match = project.githubUrl.match(/github\.com\/([^/]+\/[^/]+)/);
            if (match) {
                const repoPath = match[1].replace('.git', '');
                const baseUrl = `https://raw.githubusercontent.com/${repoPath}/main/`;
                
                // Замена относительных путей к изображениям
                html = html.replace(
                    /<img src="(?!(?:https?:\/\/))([^"]+)"/g,
                    `<img src="${baseUrl}$1"`
                );
            }
            
            return res.json({
                content: content,
                html: html,
                repo: project.githubUrl,
                language: 'ru'
            });
        }
        
        // Если русского README нет, загружаем из GitHub API
        const match = project.githubUrl.match(/github\.com\/([^/]+\/[^/]+)/);
        if (!match) {
            return res.status(400).json({ error: 'Неверный GitHub URL' });
        }

        const repoPath = match[1].replace('.git', '');

        // Получение README через GitHub API
        const readmeUrl = `https://api.github.com/repos/${repoPath}/readme`;

        const headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'GitHub-Runner-App'
        };

        // Добавляем токен если есть
        if (GITHUB_TOKEN) {
            headers['Authorization'] = `token ${GITHUB_TOKEN}`;
        }

        const response = await fetch(readmeUrl, { headers });

        if (!response.ok) {
            const errorText = response.status === 403
                ? 'Превышен лимит GitHub API. Попробуйте позже.'
                : `README не найден (ошибка ${response.status})`;
            return res.json({
                content: errorText,
                html: `<p>${errorText}</p><p><a href="https://github.com/${repoPath}" target="_blank">Открыть на GitHub →</a></p>`,
                repo: repoPath,
                language: 'en'
            });
        }

        const readmeData = await response.json();
        let content = Buffer.from(readmeData.content, 'base64').toString('utf-8');

        // Исправление путей к изображениям
        const baseUrl = `https://raw.githubusercontent.com/${repoPath}/main/`;

        // Замена относительных путей к изображениям
        content = content.replace(
            /!\[([^\]]*)\]\((?!https?:\/\/)([^)]+)\)/g,
            `![$1](${baseUrl}$2)`
        );

        // Простая конвертация Markdown в HTML с улучшенным парсингом
        const marked = require('marked');
        marked.setOptions({
            gfm: true,
            breaks: true,
            headerIds: true
        });

        let html = marked.parse(content);

        // Перевод на русский (простая замена заголовков)
        const translations = {
            'Installation': 'Установка',
            'Install': 'Установка',
            'Usage': 'Использование',
            'Examples': 'Примеры',
            'Example': 'Пример',
            'Features': 'Возможности',
            'Description': 'Описание',
            'Requirements': 'Требования',
            'Configuration': 'Конфигурация',
            'Quick Start': 'Быстрый старт',
            'Getting Started': 'Начало работы',
            'Documentation': 'Документация',
            'API Reference': 'Справочник API',
            'Contributing': 'Вклад в проект',
            'License': 'Лицензия',
            'Changelog': 'История изменений',
            'FAQ': 'Частые вопросы',
            'Troubleshooting': 'Решение проблем',
            'Dependencies': 'Зависимости',
            'Testing': 'Тестирование',
            'Development': 'Разработка',
            'Setup': 'Настройка',
            'Introduction': 'Введение',
            'Overview': 'Обзор',
            'Tutorial': 'Руководство',
            'Guide': 'Гид',
            'Commands': 'Команды',
            'Options': 'Опции',
            'Parameters': 'Параметры',
            'Output': 'Вывод',
            'Input': 'Ввод',
            'Note': 'Примечание',
            'Warning': 'Предупреждение',
            'Important': 'Важно',
            'Tip': 'Совет',
            'See also': 'Смотрите также',
            'References': 'Ссылки',
            'Resources': 'Ресурсы',
            'Support': 'Поддержка',
            'Contact': 'Контакты',
            'Authors': 'Авторы',
            'Credits': 'Благодарности',
            'Table of Contents': 'Содержание'
        };
        
        // Перевод заголовков в HTML
        Object.keys(translations).forEach(key => {
            const regex = new RegExp(`(<h[1-6][^>]*>)\\s*${key}\\s*(</h[1-6]>)`, 'gi');
            html = html.replace(regex, `$1 ${translations[key]} $2`);
        });
        
        // Добавляем кнопку перевода
        const translatedInfo = `<div style="background: rgba(0,245,255,0.1); padding: 1rem; border-radius: 8px; margin-bottom: 1rem; border-left: 4px solid var(--neon-cyan);"><strong>🇷🇺 Перевод:</strong> Основные заголовки переведены на русский. Оригинал доступен на GitHub.</div>`;
        html = translatedInfo + html;

        res.json({
            content: content,
            html: html,
            repo: repoPath,
            translated: true
        });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Получить документацию проекта (с поиском альтернатив)
app.get('/api/projects/:id/docs', async (req, res) => {
    try {
        const { id } = req.params;
        const data = readData();
        const project = data.projects.find(p => p.id === id);

        if (!project) {
            return res.status(404).json({ error: 'Проект не найден' });
        }

        const match = project.githubUrl.match(/github\.com\/([^/]+\/[^/]+)/);
        if (!match) {
            return res.status(400).json({ error: 'Неверный GitHub URL' });
        }

        const repoPath = match[1].replace('.git', '');
        const [owner, repo] = repoPath.split('/');
        
        // Список файлов для поиска
        const filesToTry = [
            'README.md', 'README.ru.md', 'README_RU.md',
            'docs/README.md', 'docs/index.md',
            'INSTALL.md', 'USAGE.md', 'GETTING_STARTED.md',
            'CONTRIBUTING.md', 'DESCRIPTION.md'
        ];
        
        const headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'GitHub-Runner-App'
        };
        if (GITHUB_TOKEN) {
            headers['Authorization'] = `token ${GITHUB_TOKEN}`;
        }
        
        let foundData = null;
        let foundFile = null;
        
        // Пробуем разные файлы
        for (const file of filesToTry) {
            const url = `https://api.github.com/repos/${owner}/${repo}/contents/${file}`;
            const response = await fetch(url, { headers });
            
            if (response.ok) {
                foundData = await response.json();
                foundFile = file;
                break;
            }
        }
        
        if (!foundData) {
            return res.json({
                success: false,
                message: 'Документация не найдена',
                files: filesToTry
            });
        }
        
        let content = Buffer.from(foundData.content, 'base64').toString('utf-8');
        const marked = require('marked');
        let html = marked.parse(content);
        
        res.json({
            success: true,
            file: foundFile,
            content: content,
            html: html,
            repo: repoPath
        });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// SPA fallback
app.get('*', (req, res) => {
    res.sendFile(path.join(__dirname, '../frontend/build/index.html'));
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`🚀 Backend запущен на http://0.0.0.0:${PORT}`);
});
