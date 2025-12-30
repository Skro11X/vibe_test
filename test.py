from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app, get_db, Base

# Используем in-memory SQLite для тестов
SQLALCHEMY_DATABASE_URL = "sqlite://" 

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Пересоздаем таблицы для тестов
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_create_note():
    response = client.post("/notes", json={"title": "Test Note", "text": "Something"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Note"
    assert "id" in data

def test_read_notes():
    # Создаем заметку
    client.post("/notes", json={"title": "Note 1", "text": "Text 1"})
    response = client.get("/notes")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_read_one_note():
    # Создаем и получаем
    create_res = client.post("/notes", json={"title": "Unique", "text": "Text"})
    note_id = create_res.json()["id"]
    
    response = client.get(f"/notes/{note_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Unique"

def test_read_note_not_found():
    response = client.get("/notes/99999")
    assert response.status_code == 404