# backend/app.py
from pathlib import Path
import uuid, json
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from langchain.schema import Document

from backend.db import get_db, engine, Base
from backend.models import Entry
from backend.vector import add_documents, search_with_scores

# ---------- Paths & setup ----------
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Create tables if missing
Base.metadata.create_all(bind=engine)

# ---------- FastAPI app FIRST ----------
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Schemas ----------
class SearchBody(BaseModel):
    query: str
    k: int = 5

class SummaryBody(BaseModel):
    # Optional start/end for replay; if omitted, summarize all
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    tone: str = "reflective"

# ---------- Helpers ----------
def extract_text_from_upload(path: str) -> str:
    """
    Hook for OCR/PDF extraction (return "" if none for now).
    Add pytesseract / pdfminer later if you want automatic text.
    """
    return ""

# ---------- Routes ----------
@app.get("/health")
def health():
    return {"ok": True, "service": "memory-lane"}

@app.post("/upload")
def upload_file(
    file: UploadFile = File(...),
    text: str = Form(""),
    db: Session = Depends(get_db),
):
    # 1) persist file
    safe_name = f"{uuid.uuid4().hex[:8]}_{Path(file.filename).name}"
    dst = UPLOAD_DIR / safe_name
    with dst.open("wb") as f:
        f.write(file.file.read())

    rel_path = str(Path("storage/uploads") / safe_name)

    # 2) extract + merge text
    extracted = extract_text_from_upload(str(dst)) or ""
    merged_text = " ".join(t for t in [text.strip(), extracted.strip()] if t).strip() or None

    # 3) save DB (serialize meta as JSON string for SQLite)
    meta = json.dumps({"original_name": file.filename})
    e = Entry(type="file", text=merged_text, file_path=rel_path, meta=meta)
    db.add(e)
    db.commit()
    db.refresh(e)

    # 4) index if we have text
    if merged_text:
        add_documents([
            Document(page_content=merged_text, metadata={"id": e.id, "type": "file", "path": rel_path})
        ])

    return {"ok": True, "id": e.id, "path": rel_path, "text_indexed": bool(merged_text)}

@app.post("/capture/text")
def capture_text(caption: str = Form(...), db: Session = Depends(get_db)):
    e = Entry(type="text", text=caption, file_path=None, meta=None)
    db.add(e)
    db.commit()
    db.refresh(e)
    add_documents([Document(page_content=caption, metadata={"id": e.id, "type": "text"})])
    return {"ok": True, "id": e.id}

@app.get("/timeline")
def timeline(db: Session = Depends(get_db)):
    items = db.query(Entry).order_by(Entry.created_at.desc()).all()
    return [
        {
            "id": x.id,
            "type": x.type,
            "text": x.text,
            "file_path": x.file_path,
            "created_at": x.created_at.isoformat() if x.created_at else None,
        }
        for x in items
    ]

@app.post("/search")
def search(body: SearchBody, db: Session = Depends(get_db)):
    results = search_with_scores(body.query, k=body.k)
    return [
        {
            "text": doc.page_content,
            "score": float(score),
            "meta": doc.metadata,
        }
        for doc, score in results
    ]

@app.post("/replay/summary")
def replay_summary(body: SummaryBody, db: Session = Depends(get_db)):
    # Gather all text entries in range (or all if no start/end)
    q = db.query(Entry).filter(Entry.text.isnot(None))
    if body.start:
        q = q.filter(Entry.created_at >= body.start)
    if body.end:
        q = q.filter(Entry.created_at <= body.end)
    rows = q.order_by(Entry.created_at.asc()).all()

    texts: List[str] = []
    for r in rows:
        ts = r.created_at.isoformat(" ", "seconds") if r.created_at else ""
        prefix = f"[{ts}] " if ts else ""
        if r.text:
            texts.append(prefix + r.text)

    if not texts:
        raise HTTPException(status_code=404, detail="No text content in range")

    # Use your local LLM to summarize; for now, return concatenated preview
    # Replace with your ChatOllama chain if you want a true summary
    combined = "\n".join(texts[:50])
    fake_summary = f"({body.tone} summary) {combined[:1200]}"
    return {"summary": fake_summary}
