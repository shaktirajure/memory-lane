# backend/models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, func
from .db import Base

class Entry(Base):
    __tablename__ = "entries"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(20), nullable=False)    # "text" | "file"
    text = Column(Text, nullable=True)           # searchable text (caption/OCR/etc)
    file_path = Column(Text, nullable=True)      # relative path to upload in storage/uploads
    meta = Column(Text, nullable=True)           # JSON string (serialized before insert)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self) -> str:
        return f"<Entry id={self.id} type={self.type}>"
