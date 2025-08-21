# Memory Lane — AI Time-Capsule

**Memory Lane** lets you capture moments (text + photos), search them later with semantic similarity, and generate a reflective “replay” summary for any time window.  
It’s a full-stack project:

- **Frontend:** React + Vite + Tailwind CSS  
- **Backend:** FastAPI + SQLite + FAISS vector store  
- **AI:** Ollama (🔤 `nomic-embed-text` for embeddings, 🧠 `llama3` for summaries)  

---

## ✨ Features

- **Capture memories** — Add text and/or photo memories.  
- **Semantic search** — Ask natural questions (“sunny bike ride”) and retrieve the most relevant entries.  
- **Replay (summary)** — Generate reflective recaps over any time window with `llama3`.

---

## 📂 Project Structure

memory-lane/
├── backend/ # FastAPI service
│ ├── app.py # API routes
│ ├── models.py # SQLAlchemy ORM models
│ ├── db.py # DB session / engine
│ ├── vector.py # FAISS index + embeddings
│ ├── processing.py # OCR/EXIF hooks (optional)
│ └── storage/ # uploads/, faiss/
├── memory-lane-frontend/ # React + Vite + Tailwind app
│ ├── src/
│ │ ├── App.jsx
│ │ ├── api.js # FastAPI calls
│ │ └── components/
│ │ └── ui.jsx # Small UI primitives
│ ├── index.html
│ ├── package.json
│ └── tailwind.config.js
├── memory.db # SQLite database (created at runtime)
└── storage/ # Top-level storage (optional mirror)



**Data paths:**
- SQLite DB → `memory.db`  
- Uploads → `backend/storage/uploads/`  
- FAISS index → `backend/storage/faiss/`  

---

## ⚙️ Prerequisites

- **Python** 3.10+  
- **Node.js** **≥ 20.19** or **≥ 22.12** (Vite requires this)  
- **Ollama** installed and running locally (`ollama serve`)  
  - Models:
    ```bash
    ollama pull nomic-embed-text
    ollama pull llama3
    ```

---

## 🚀 Quick Start

### 1) Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Run FastAPI on http://127.0.0.1:8000
python -m uvicorn backend.app:app --reload --port 8000

Health check → http://127.0.0.1:8000/health

API docs → http://127.0.0.1:8000/docs


Usage

Capture → Add a text memory and/or photo.

Timeline → Click Reload to view latest memories.

Search → Enter a query (e.g., “morning run”) → Go.

Replay → Click Generate Summary to see a reflective reca


API Overview

Available at /docs.
Examples:

POST /entries/text

{ "text": "Went for a run in the morning. Great weather, felt energized." }


POST /upload → multipart file upload

POST /search

{ "query": "morning run", "k": 5 }


POST /replay/summary

{ "start": "2025-08-19T00:00:00Z", "end": "2025-08-20T23:59:59Z", "tone": "reflective" }

Development Tips

Reset local data:

rm memory.db
rm -rf backend/storage/faiss/*
rm -rf backend/storage/uploads/*


Check Ollama models:

ollama list
# should show llama3 and nomic-embed-text

Why this is useful

Personal time capsule powered by AI.

Portfolio example for RAG pipelines (embed → store → retrieve → summarize).

Shows FastAPI + FAISS + Ollama working with a modern React/Tailwind frontend.

🗺️ Roadmap

User accounts + authentication

Cloud file storage (S3, GCS)

OCR + auto text extraction from images

Location & tagging system

Export/import memories