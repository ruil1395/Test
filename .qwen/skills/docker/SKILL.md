# Docker Skill

Скил для работы с Docker и контейнерами.

## Возможности

- Создание Dockerfile
- Настройка docker-compose.yml
- Сборка образов: `docker build`
- Запуск контейнеров: `docker run`, `docker-compose up`
- Управление образами и контейнерами
- Оптимизация Dockerfile (multi-stage)
- Docker Best Practices

## Команды

```bash
# Сборка образа
docker build -t myapp .

# Запуск контейнера
docker run -p 8080:80 myapp

# Docker Compose
docker-compose up -d
docker-compose down

# Просмотр логов
docker logs <container>

# Очистка
docker system prune -a
```

## Пример Dockerfile

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

## Пример docker-compose.yml

```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8080:80"
    environment:
      - DEBUG=true
```
