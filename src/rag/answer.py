from src.config import RAG_MIN_SCORE, FALLBACK
from src.rag.retrieve import search_documents
from src.rag.llm import generate
from src.rag.prompt_loader import load

def grounded_answer(question: str, tags: list[str], memory: str = "") -> dict:
    chunks = search_documents(question, tags)
    if not chunks or chunks[0]["similarity"] < RAG_MIN_SCORE:
        return {"answer": FALLBACK, "sources": [], "confident": False}

    excerpts = "\n\n".join(f"[{i + 1}] (source: {c['source']})\n{c['chunk_text']}"
                           for i, c in enumerate(chunks))
    parts = [f"Excerpts:\n{excerpts}"]
    if memory:
        parts.append(f"Conversation so far (context only, not a source):\n{memory}")
    parts.append(f"Question: {question}")

    answer = generate("\n\n".join(parts), system=load("grounded_answer"))
    sources = sorted({c["source"] for c in chunks})
    return {"answer": answer.strip(), "sources": sources, "confident": True}