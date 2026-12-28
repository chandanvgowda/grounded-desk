import csv, os, re
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client
from fastembed import TextEmbedding
from pypdf import PdfReader

load_dotenv()
DATA = Path("data/synthetic")
MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SOURCES = {
    "catalog.csv": "public",
    "delivery_policy.pdf": "public",
    "price_sheet.csv": "sales",
    "freight.csv": "sales",
    "sop_returns.md": "support",
    "supplier_terms.md": "admin",
}
# Files whose rules should each be a separate chunk (one sentence per chunk).
PER_SENTENCE = {"delivery_policy.pdf"}

def csv_to_text(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return "\n".join("; ".join(f"{k}: {v}" for k, v in r.items()) for r in rows)

def read(path):
    if path.suffix == ".csv":
        return csv_to_text(path)
    if path.suffix == ".pdf":
        return "\n".join(p.extract_text() or "" for p in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8")

def chunk(text, size=150, overlap=30):
    words = re.sub(r"\s+", " ", text).strip().split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]

def sentence_chunks(text):
    flat = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+", flat)
    return [p.strip() for p in parts if len(p.strip()) > 20]

def make_chunks(name, text):
    if name in PER_SENTENCE:
        return sentence_chunks(text)
    return chunk(text)

def main():
    sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])
    model = TextEmbedding(MODEL)
    sb.table("documents").delete().in_("source", list(SOURCES)).execute()  # idempotent re-runs
    total = 0
    for name, tag in SOURCES.items():
        chunks = make_chunks(name, read(DATA / name))
        vectors = list(model.embed(chunks))
        rows = [{"source": name, "chunk_text": c, "access_tag": tag, "embedding": v.tolist()}
                for c, v in zip(chunks, vectors)]
        for i in range(0, len(rows), 100):
            sb.table("documents").insert(rows[i:i + 100]).execute()
        print(f"{name}: {len(rows)} chunks ({tag})")
        total += len(rows)
    print("Total chunks:", total)

if __name__ == "__main__":
    main()