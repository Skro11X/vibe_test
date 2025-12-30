README.md (Инструкция)
code Markdown

    
# Simple Notes Service

REST API сервис для управления заметками.

## Стек
- Python 3.11+
- FastAPI
- SQLAlchemy (SQLite)
- Pydantic
- Docker

## Запуск

### Способ 1: Docker (Рекомендуемый)
1. Убедитесь, что Docker установлен.
2. Запустите команду:
   ```bash
   docker-compose up --build
    ```
  

    Сервис доступен по адресу: http://localhost:8000

    Документация (Swagger UI): http://localhost:8000/docs

# Способ 2: Локально (без Docker)

    Создайте виртуальное окружение и активируйте его:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```
  

Установите зависимости:
```bash
pip install -r requirements.txt
```
  

Запустите сервер:
```bash 
    uvicorn main:app --reload
```
      

Тестирование

Для запуска тестов выполните:
```bash
pytest
```

  

Эндпоинты

    POST /notes - Создать заметку (JSON: { "title": "...", "text": "..." })

    GET /notes - Получить список всех заметок

    GET /notes/{id} - Получить заметку по ID



### Что было сделано для соответствия требованиям:
1.  **FastAPI & Pydantic:** Обеспечивают автоматическую валидацию (если не передать `title`, вернется 422 Unprocessable Entity) и генерацию документации Swagger.
2.  **SQLite & SQLAlchemy:** Данные сохраняются в файл `notes.db`. Используется ORM для безопасности от SQL-инъекций.
3.  **Обработка ошибок:** Добавлен `HTTPException` на 404 статус, если ID не найден.
4.  **Docker:** Упаковано в контейнер, данные пробрасываются через volume, чтобы не пропадали при перезапуске контейнера.
5.  **Тесты:** Покрывают основные сценарии (создание, чтение списка, чтение одной, ошибка 404). Изолированы через in-memory БД.

  