from pydantic import BaseModel, Field
from typing import Optional, Any, List
from datetime import datetime

class EntryCreateText(BaseModel):
    text: str = Field(min_length=1)

class EntryOut(BaseModel):
    id: int
    type: str
    text: Optional[str] = None
    file_path: Optional[str] = None
    meta: Optional[Any] = None             # <-- rename here too
    created_at: datetime
    class Config:
        from_attributes = True

class SearchRequest(BaseModel):
    query: str
    k: int = 5

class ReplayRequest(BaseModel):
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    tone: Optional[str] = "reflective"
