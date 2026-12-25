from functools import lru_cache
from fastembed import TextEmbedding

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

@lru_cache(maxsize=1)
def _model():
    return TextEmbedding(MODEL_NAME)

def embed_one(text: str) -> list[float]:
    return next(iter(_model().embed([text]))).tolist()