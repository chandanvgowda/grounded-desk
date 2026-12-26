from src.config import LEAD_QUANTITY_THRESHOLD
from src.rag.pricing import build_quote
from src.db.client import db
from src.audit import log_action

def handle_lead(fields, conversation_id: str | None = None) -> dict:
    if not fields.quantity or fields.quantity < LEAD_QUANTITY_THRESHOLD:
        return {"hot": False}
    quote = None
    if fields.product_code and fields.delivery_city:
        try:
            quote = build_quote([{"product_code": fields.product_code,
                                  "quantity": fields.quantity}], fields.delivery_city)
            quote["status"] = "draft, valid for 14 days, requires human approval"
        except ValueError:
            quote = None
    payload = {"fields": fields.model_dump(), "quote": quote}
    row = db().table("leads").insert({
        "conversation_id": conversation_id,
        "payload": payload,
        "status": "new",
    }).execute().data[0]
    log_action("system", None, "lead_created", str(row["id"]))
    return {"hot": True, "lead_id": row["id"], "quote": quote}