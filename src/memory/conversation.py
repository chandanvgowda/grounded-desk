import re
from src.db.client import db
from src.rag.llm import generate
from src.rag.prompt_loader import load

PHONE = re.compile(r"\+?\d[\d\s\-]{8,}\d")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TAX_ID = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]\dZ[A-Z\d]\b")  # GSTIN format

def redact(text: str) -> tuple[str, bool]:
    original = text
    for pattern in (EMAIL, TAX_ID, PHONE):
        text = pattern.sub("[REDACTED]", text)
    return text, text != original

def get_or_create_conversation(owner_id: str, conversation_id: str | None) -> str:
    if conversation_id:
        rows = db().table("conversations").select("id") \
            .eq("id", conversation_id).eq("owner_type", "customer") \
            .eq("owner_id", owner_id).execute().data
        if rows:
            return rows[0]["id"]
        # Not found for this owner: treat as "not found", never reveal others' chats.
        raise LookupError("conversation not found")
    row = db().table("conversations").insert({
        "owner_type": "customer", "owner_id": owner_id,
    }).execute().data[0]
    return row["id"]

def recent_messages(owner_id: str, conversation_id: str, limit: int = 6) -> list[dict]:
    # Owner check first, so another customer's conversation_id returns nothing.
    get_or_create_conversation(owner_id, conversation_id)
    rows = db().table("messages").select("role,content") \
        .eq("conversation_id", conversation_id) \
        .order("id", desc=True).limit(limit).execute().data
    return list(reversed(rows))

def save_message(conversation_id: str, role: str, content: str) -> None:
    clean, was_redacted = redact(content)
    db().table("messages").insert({
        "conversation_id": conversation_id,
        "role": role,
        "content": clean,
        "redacted": was_redacted,
    }).execute()

def maybe_summarize(owner_id: str, conversation_id: str) -> None:
    # Summarize when there are more than 6 messages since the last summary.
    msgs = db().table("messages").select("id,role,content") \
        .eq("conversation_id", conversation_id).order("id").execute().data
    if len(msgs) <= 6:
        return
    older = msgs[:-6]
    text = "\n".join(f"{m['role']}: {m['content']}" for m in older)
    summary = generate(f"Conversation:\n{text}", system=load("memory_summary"), temperature=0.0)
    db().table("memory_summaries").insert({
        "conversation_id": conversation_id,
        "summary_text": summary.strip(),
    }).execute()