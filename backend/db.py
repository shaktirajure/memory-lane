# backend/db.py
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# memory.db sits at the project root: memory-lane/memory.db
DB_PATH = (Path(__file__).resolve().parent.parent / "memory.db").as_posix()
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# SQLite: check_same_thread=False for FastAPI
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
