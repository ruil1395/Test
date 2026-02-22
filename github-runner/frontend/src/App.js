import React, { useState, useEffect } from 'react';
import axios from 'axios';
import 'bootstrap/dist/css/bootstrap.min.css';
import './App.css';

const API_URL = window.location.origin.replace('3000', '3001');

function App() {
  const [data, setData] = useState({ categories: [], projects: [] });
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [showAddModal, setShowAddModal] = useState(false);
  const [newProject, setNewProject] = useState({ githubUrl: '', categoryId: 'utils', customName: '' });
  const [loading, setLoading] = useState(true);
  const [darkMode, setDarkMode] = useState(true);
  const [showQR, setShowQR] = useState(false);
  const [isIPad, setIsIPad] = useState(false);
  const [showCategories, setShowCategories] = useState(false);
  const [error, setError] = useState(null);
  const [showReadme, setShowReadme] = useState(false);
  const [selectedProject, setSelectedProject] = useState(null);
  const [readmeContent, setReadmeContent] = useState(null);
  const [readmeLoading, setReadmeLoading] = useState(false);

  useEffect(() => {
    const checkIPad = () => {
      const isIPadDevice = /iPad/i.test(navigator.userAgent) ||
        (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
      setIsIPad(isIPadDevice);
      if (isIPadDevice) {
        document.body.classList.add('ipad-mode');
      }
    };
    checkIPad();
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/data`);
      console.log('Получены данные:', response.data);
      setData(response.data || { categories: [], projects: [] });
      setLoading(false);
    } catch (err) {
      console.error('Ошибка загрузки:', err);
      setError(err.message);
      setLoading(false);
    }
  };

  const handleAddProject = async () => {
    if (!newProject.githubUrl) return;
    
    try {
      await axios.post(`${API_URL}/api/projects`, newProject);
      setNewProject({ githubUrl: '', categoryId: 'utils', customName: '' });
      setShowAddModal(false);
      fetchData();
    } catch (error) {
      alert('Ошибка: ' + (error.response?.data?.error || error.message));
    }
  };

  const handleDeleteProject = async (id) => {
    // eslint-disable-next-line no-restricted-globals
    if (confirm('Удалить этот проект?')) {
      try {
        await axios.delete(`${API_URL}/api/projects/${id}`);
        fetchData();
      } catch (error) {
        alert('Ошибка при удалении');
      }
    }
  };

  const handleCloneProject = async (id) => {
    try {
      await axios.post(`${API_URL}/api/projects/${id}/clone`);
      fetchData();
    } catch (error) {
      alert('Ошибка при клонировании: ' + error.message);
    }
  };

  const handleOpenReadme = async (project) => {
    setSelectedProject(project);
    setShowReadme(true);
    setReadmeLoading(true);
    setReadmeContent(null);
    
    try {
      const response = await axios.get(`${API_URL}/api/projects/${project.id}/readme`);
      setReadmeContent(response.data);
    } catch (error) {
      setReadmeContent({
        html: '<p>❌ Не удалось загрузить README</p>',
        content: 'Ошибка загрузки'
      });
    } finally {
      setReadmeLoading(false);
    }
  };

  const handleRunProject = async (id) => {
    const command = prompt('Введите команду запуска (например: python3 main.py или node index.js):');
    if (!command) return;

    const [cmd, ...args] = command.split(' ');
    try {
      await axios.post(`${API_URL}/api/projects/${id}/run`, { command: cmd, args });
      alert('Приложение запущено! Проверьте вывод в консоли.');
      fetchData();
    } catch (error) {
      alert('Ошибка при запуске: ' + error.message);
    }
  };

  const filteredProjects = selectedCategory === 'all'
    ? (data.projects || [])
    : (data.projects || []).filter(p => p.categoryId === selectedCategory);

  const getStatusBadge = (status) => {
    const badges = {
      'not_cloned': <span className="badge bg-secondary">Не клонирован</span>,
      'cloning': <span className="badge bg-warning text-dark">Клонирование...</span>,
      'ready': <span className="badge bg-success">Готов</span>,
      'error': <span className="badge bg-danger">Ошибка</span>
    };
    return badges[status] || badges['not_cloned'];
  };

  // Генерация QR-кода
  const getQRCodeURL = () => {
    const currentURL = window.location.origin;
    return `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(currentURL)}`;
  };

  return (
    <div className={`app ${darkMode ? 'dark-mode' : 'light-mode'}`}>
      {/* Header */}
      <header className="app-header">
        <div className="container">
          <div className="header-content">
            <h1 className="logo">🚀 GitHub Runner</h1>
            <div className="header-actions">
              <button 
                className="btn btn-qr" 
                onClick={() => setShowQR(true)}
                title="QR-код для доступа"
              >
                📱
              </button>
              <button 
                className="btn btn-theme" 
                onClick={() => setDarkMode(!darkMode)}
                title={darkMode ? 'Светлая тема' : 'Тёмная тема'}
              >
                {darkMode ? '☀️' : '🌙'}
              </button>
              <button 
                className="btn btn-primary"
                onClick={() => setShowAddModal(true)}
              >
                ➕ Добавить проект
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Categories */}
      <nav className="categories-nav">
        <div className="container">
          <button
            className={`category-btn main-category-btn ${selectedCategory === 'all' ? 'active' : ''} ${showCategories ? 'open' : ''}`}
            onClick={() => setShowCategories(!showCategories)}
            disabled={loading}
          >
            📋 Все {loading ? '...' : (showCategories ? '▲' : '▼')}
          </button>

          <div className={`categories-dropdown ${showCategories ? 'show' : ''}`}>
            {data.categories && data.categories.length > 0 ? (
              data.categories.map(cat => (
                <button
                  key={cat.id}
                  className={`category-btn dropdown-item ${selectedCategory === cat.id ? 'active' : ''}`}
                  onClick={() => {
                    setSelectedCategory(cat.id);
                    setShowCategories(false);
                  }}
                >
                  {cat.icon} {cat.name}
                </button>
              ))
            ) : (
              !loading && <div className="empty-categories">Загрузка категорий...</div>
            )}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="main-content">
        <div className="container">
          {loading ? (
            <div className="loading">⏳ Загрузка...</div>
          ) : error ? (
            <div className="error-state">
              <p>❌ Ошибка: {error}</p>
              <button className="btn btn-primary" onClick={fetchData}>🔄 Повторить</button>
            </div>
          ) : filteredProjects.length === 0 ? (
            <div className="empty-state">
              <hr className="section-divider" />
            </div>
          ) : (
            <div className="projects-grid">
              {filteredProjects.map((project, index) => (
                <div 
                  key={project.id} 
                  className="project-card"
                  style={{ animationDelay: `${index * 0.1}s` }}
                >
                  <div className="card-header">
                    <h3 className="project-name">{project.name}</h3>
                    <button 
                      className="btn-delete"
                      onClick={() => handleDeleteProject(project.id)}
                    >
                      ✕
                    </button>
                  </div>
                  <p className="project-description">
                    {project.description || 'Описание отсутствует'}
                  </p>
                  <div className="project-meta">
                    {project.stars > 0 && (
                      <span className="meta-item">⭐ {project.stars}</span>
                    )}
                    {project.language && (
                      <span className="meta-item">💻 {project.language}</span>
                    )}
                    <span className="meta-item">{getStatusBadge(project.status)}</span>
                  </div>
                  <div className="project-actions">
                    <button
                      className="btn btn-readme"
                      onClick={() => handleOpenReadme(project)}
                    >
                      📄 README
                    </button>
                    
                    {project.status === 'not_cloned' && (
                      <button
                        className="btn btn-clone"
                        onClick={() => handleCloneProject(project.id)}
                      >
                        📥 Клонировать
                      </button>
                    )}
                    {project.status === 'ready' && (
                      <button
                        className="btn btn-run"
                        onClick={() => handleRunProject(project.id)}
                      >
                        ▶️ Запустить
                      </button>
                    )}
                    {project.status === 'cloning' && (
                      <span className="cloning-text">⏳ Клонирование...</span>
                    )}
                    <a 
                      href={project.githubUrl} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="btn btn-github"
                    >
                      🔗 GitHub
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* QR Modal */}
      {showQR && (
        <div className="modal-overlay" onClick={() => setShowQR(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <h2>📱 Откройте на iPad</h2>
            <div className="qr-container">
              <img src={getQRCodeURL()} alt="QR Code" className="qr-code" />
            </div>
            <p className="qr-instruction">
              Отсканируйте QR-код камерой iPad или iPhone
            </p>
            <p className="qr-url">
              {window.location.origin}
            </p>
            <div className="modal-actions">
              <button className="btn btn-secondary" onClick={() => setShowQR(false)}>
                Закрыть
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add Project Modal */}
      {showAddModal && (
        <div className="modal-overlay" onClick={() => setShowAddModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <h2>Добавить проект из GitHub</h2>
            <div className="form-group">
              <label>GitHub URL</label>
              <input
                type="text"
                className="form-control"
                placeholder="https://github.com/username/repo"
                value={newProject.githubUrl}
                onChange={e => setNewProject({...newProject, githubUrl: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Название (опционально)</label>
              <input
                type="text"
                className="form-control"
                placeholder="Оставьте пустым для авто"
                value={newProject.customName}
                onChange={e => setNewProject({...newProject, customName: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Категория</label>
              <select
                className="form-control"
                value={newProject.categoryId}
                onChange={e => setNewProject({...newProject, categoryId: e.target.value})}
              >
                {data.categories && data.categories.map(cat => (
                  <option key={cat.id} value={cat.id}>{cat.icon} {cat.name}</option>
                ))}
              </select>
            </div>
            <div className="modal-actions">
              <button className="btn btn-secondary" onClick={() => setShowAddModal(false)}>
                Отмена
              </button>
              <button className="btn btn-primary" onClick={handleAddProject}>
                Добавить
              </button>
            </div>
          </div>
        </div>
      )}

      {/* README Modal */}
      {showReadme && selectedProject && (
        <div className="modal-overlay readme-overlay" onClick={() => setShowReadme(false)}>
          <div className="modal-content readme-modal" onClick={e => e.stopPropagation()}>
            <div className="readme-header">
              <h2>📄 {selectedProject.name} - README</h2>
              <button className="btn-close" onClick={() => setShowReadme(false)}>✕</button>
            </div>
            
            <div className="readme-body">
              {readmeLoading ? (
                <div className="loading">⏳ Загрузка README...</div>
              ) : readmeContent ? (
                <div>
                  <div className="readme-info">
                    <p>📂 Репозиторий: <code>{readmeContent.repo || selectedProject.githubUrl}</code></p>
                  </div>
                  <div 
                    className="readme-content markdown-body"
                    dangerouslySetInnerHTML={{ __html: readmeContent.html }}
                  />
                </div>
              ) : null}
            </div>
            
            <div className="readme-footer">
              <a 
                href={selectedProject.githubUrl} 
                target="_blank" 
                rel="noopener noreferrer"
                className="btn btn-github"
              >
                🔗 Открыть на GitHub
              </a>
              <button className="btn btn-secondary" onClick={() => setShowReadme(false)}>
                Закрыть
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="app-footer">
        <p>GitHub Runner © 2026 | Создано с ❤️</p>
      </footer>
    </div>
  );
}

export default App;
