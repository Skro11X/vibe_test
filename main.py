from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import sessionmaker, Session, declarative_base

# --- Конфигурация базы данных (SQLite) ---
DATABASE_URL = "sqlite:///./notes.db"

# Создаем движок. connect_args нужен только для SQLite
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- SQLAlchemy Модели ---
class NoteDB(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Создаем таблицы при старте (для простоты)
Base.metadata.create_all(bind=engine)

# --- Pydantic Схемы (Валидация) ---
class NoteBase(BaseModel):
    title: str
    text: str

class NoteCreate(NoteBase):
    pass

class NoteResponse(NoteBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True # Позволяет Pydantic читать данные из ORM объектов

# --- Приложение FastAPI ---
app = FastAPI(title="Notes Service")

# Dependency для получения сессии БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Эндпоинты ---

@app.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    """Создать новую заметку"""
    db_note = NoteDB(title=note.title, text=note.text)
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note

@app.get("/notes", response_model=List[NoteResponse])
def read_notes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список заметок (с пагинацией)"""
    notes = db.query(NoteDB).offset(skip).limit(limit).all()
    return notes

@app.get("/notes/{note_id}", response_model=NoteResponse)
def read_note(note_id: int, db: Session = Depends(get_db)):
    """Получить одну заметку по ID"""
    note = db.query(NoteDB).filter(NoteDB.id == note_id).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note