from src.db.client import db
from src.rag.embed import embed_one
from src.config import TOP_K

def search_documents(question: str, tags: list[str], k: int = TOP_K) -> list[dict]:
    res = db().rpc("match_documents", {
        "query_embedding": embed_one(question),
        "match_count": k,
        "allowed_tags": tags,
    }).execute()
    return res.data or []