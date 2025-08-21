from typing import Optional
from langchain_community.document_loaders import PyPDFLoader

def extract_text_from_pdf(path: str) -> Optional[str]:
    try:
        pages = PyPDFLoader(path).load()
        return "\n\n".join(p.page_content for p in pages)
    except Exception:
        return None
