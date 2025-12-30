import sqlite3
import uvicorn
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Template

# --- Конфигурация ---
DB_NAME = "notes.db"
app = FastAPI(title="Simple Notes")

# --- HTML Шаблон (встроен прямо в код для однофайловости) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Мои Заметки</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { background-color: #f8f9fa; padding-top: 50px; }
        .note-card { transition: 0.2s; }
        .note-card:hover { transform: translateY(-3px); box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
        .container { max-width: 800px; }
    </style>
</head>
<body>
    <div class="container">
        <h1 class="text-center mb-4">📝 Мои Заметки</h1>
        
        <!-- Форма добавления -->
        <div class="card shadow-sm mb-5">
            <div class="card-body">
                <form action="/add" method="post" class="d-flex gap-2">
                    <input type="text" name="content" class="form-control" placeholder="Напишите что-нибудь..." required autocomplete="off">
                    <button type="submit" class="btn btn-primary">Добавить</button>
                </form>
            </div>
        </div>

        <!-- Список заметок -->
        <div class="row row-cols-1 row-cols-md-2 g-3">
            {% for note in notes %}
            <div class="col">
                <div class="card h-100 shadow-sm note-card">
                    <div class="card-body d-flex justify-content-between align-items-center">
                        <p class="card-text mb-0">{{ note.content }}</p>
                        <form action="/delete/{{ note.id }}" method="post" style="margin-left: 10px;">
                            <button type="submit" class="btn btn-outline-danger btn-sm" title="Удалить">&times;</button>
                        </form>
                    </div>
                    <div class="card-footer text-muted" style="font-size: 0.8em;">
                        ID: {{ note.id }}
                    </div>
                </div>
            </div>
            {% else %}
            <div class="col-12 text-center text-muted">
                <p>Заметок пока нет. Создайте первую!</p>
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
"""

# --- Работа с БД ---
def init_db():
    """Создает таблицу, если она не существует"""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT)")

def get_all_notes():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row  # Чтобы обращаться к полям по имени
        cursor = conn.execute("SELECT * FROM notes ORDER BY id DESC")
        return cursor.fetchall()

def add_note_to_db(content: str):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO notes (content) VALUES (?)", (content,))

def delete_note_from_db(note_id: int):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))

# --- События запуска ---
@app.on_event("startup")
def on_startup():
    init_db()

# --- Эндпоинты ---
@app.get("/", response_class=HTMLResponse)
def read_notes(request: Request):
    notes = get_all_notes()
    # Рендерим шаблон вручную, используя Jinja2 Template
    template = Template(HTML_TEMPLATE)
    return template.render(notes=notes)

@app.post("/add")
def add_note(content: str = Form(...)):
    add_note_to_db(content)
    return RedirectResponse(url="/", status_code=303)

@app.post("/delete/{note_id}")
def delete_note(note_id: int):
    delete_note_from_db(note_id)
    return RedirectResponse(url="/", status_code=303)

# --- Запуск (для отладки через python main.py) ---
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)