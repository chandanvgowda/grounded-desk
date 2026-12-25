from src.rag.embed import embed_one
from src.db.client import db

ALL_TAGS = ["public", "sales", "support", "admin"]
QUESTIONS = [
    ("What is the minimum order for Torque wrench?", "catalog.csv"),
    ("What is the minimum order for Safety helmet?", "catalog.csv"),
    ("What material is the Cable gland made from?", "catalog.csv"),
    ("Which category is Epoxy primer in?", "catalog.csv"),
    ("What is the specification of Stretch film?", "catalog.csv"),
    ("What is the minimum order for Hex bolt?", "catalog.csv"),
    ("Which category does Gear oil belong to?", "catalog.csv"),
    ("What is the minimum order for Steel flat bar?", "catalog.csv"),
    ("Do you stock Hydraulic filter?", "catalog.csv"),
    ("Is Work gloves a Safety product?", "catalog.csv"),
    ("How long does standard delivery take in metro cities?", "delivery_policy.pdf"),
    ("What is the return window for delivered goods?", "delivery_policy.pdf"),
    ("Is a restocking fee charged on returns?", "delivery_policy.pdf"),
    ("Which products have BIS certification documents?", "delivery_policy.pdf"),
    ("How long does delivery take outside metro cities?", "delivery_policy.pdf"),
    ("How must a return request be logged?", "sop_returns.md"),
    ("Who approves refunds above Rs 25,000?", "sop_returns.md"),
    ("How long do refunds take after inspection?", "sop_returns.md"),
    ("What is checked before restocking a returned item?", "sop_returns.md"),
    ("What must staff do for damaged in transit returns?", "sop_returns.md"),
    ("What are the supplier payment terms?", "supplier_terms.md"),
    ("How long does a supplier have to deliver a purchase order?", "supplier_terms.md"),
    ("What is the late delivery penalty for suppliers?", "supplier_terms.md"),
    ("What currency are supplier invoices in?", "supplier_terms.md"),
    ("What warranty do suppliers provide?", "supplier_terms.md"),
    ("What is the unit price tier for 100 to 499 units?", "price_sheet.csv"),
    ("What is the freight charge for Chennai?", "freight.csv"),
    ("What GST rate applies to products?", "price_sheet.csv"),
    ("What is the price tier for 500 units or more?", "price_sheet.csv"),
    ("Which cities have a freight charge?", "freight.csv"),
]

def recall_at_5():
    hits = 0
    for question, expected in QUESTIONS:
        res = db().rpc("match_documents", {
            "query_embedding": embed_one(question),
            "match_count": 5,
            "allowed_tags": ALL_TAGS,
        }).execute().data or []
        if any(r["source"] == expected for r in res):
            hits += 1
    score = hits / len(QUESTIONS)
    print(f"recall@5 = {score:.2f} ({hits}/{len(QUESTIONS)})")
    with open("docs/results.md", "a", encoding="utf-8") as f:
        f.write(f"\n- Retrieval recall@5: {score:.2f} ({hits}/{len(QUESTIONS)})\n")
    return score

if __name__ == "__main__":
    recall_at_5()