# 📄 README Viewer

Функция просмотра подробного описания проектов с загрузкой README из GitHub.

## 🚀 Возможности

- 📖 **Загрузка README** из GitHub репозитория
- 🎨 **Киберпанк дизайн** с подсветкой синтаксиса
- 🔗 **Ссылка на GitHub** для перехода в репозиторий
- 📱 **Адаптивный интерфейс** для iPad и десктопа
- ⚡ **Быстрая загрузка** с кэшированием

## 💡 Использование

1. **Откройте приложение** на iPad или в браузере
2. **Найдите проект** в списке
3. **Нажмите кнопку "📄 README"** на карточке проекта
4. **Изучите подробное описание** с примерами использования

## 🎯 Функции

### Модальное окно README

- **Заголовок** с названием проекта
- **Информация** о репозитории
- **Контент** с Markdown форматированием
- **Кнопки действий**:
  - 🔗 Открыть на GitHub
  - ❌ Закрыть

### Поддерживаемые элементы Markdown

- ✅ Заголовки (H1-H6)
- ✅ Списки (маркированные и нумерованные)
- ✅ Код (inline и блоки)
- ✅ Ссылки
- ✅ Изображения
- ✅ Таблицы
- ✅ Цитаты

## 🛠️ Технические детали

### Backend API

**Endpoint:** `GET /api/projects/:id/readme`

**Ответ:**
```json
{
  "content": "Исходный текст README",
  "html": "<h1>README</h1>...",
  "repo": "owner/repo"
}
```

### Frontend компонент

```javascript
const handleOpenReadme = async (project) => {
  setSelectedProject(project);
  setShowReadme(true);
  
  const response = await axios.get(
    `${API_URL}/api/projects/${project.id}/readme`
  );
  setReadmeContent(response.data);
};
```

## ⚠️ Ограничения

- **GitHub API Rate Limit:** 60 запросов/час без токена
- **Приватные репозитории:** Не поддерживаются
- **Большие README:** Могут долго загружаться

## 🔧 Настройка

Для увеличения лимита GitHub API добавьте токен в backend:

```javascript
// server.js
const readmeUrl = `https://api.github.com/repos/${repoPath}/readme`;

const response = await fetch(readmeUrl, {
    headers: {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'GitHub-Runner-App',
        'Authorization': `token ${GITHUB_TOKEN}`  // Добавьте это
    }
});
```

Токен создайте на: https://github.com/settings/tokens

## 📸 Скриншоты

### Киберпанк тема
- Неоновые заголовки
- Тёмный фон
- Подсветка кода

### Адаптивность
- Полноэкранный режим на iPad
- Прокрутка для длинных README
- Удобное закрытие по клику вне окна

## 🎨 Стили

Основные CSS классы:

```css
.readme-overlay      /* Затемнение фона */
.readme-modal        /* Основное окно */
.readme-header       /* Заголовок с кнопкой закрытия */
.readme-body         /* Тело с прокруткой */
.readme-content      /* Markdown контент */
.readme-footer       /* Кнопки действий */
```

## 🔄 Будущие улучшения

- [ ] Перевод README на русский (AI)
- [ ] Кэширование загруженных README
- [ ] Поиск по тексту README
- [ ] Экспорт в PDF
- [ ] История просмотренных README

---

**Создано с ❤️ для GitHub Runner**
