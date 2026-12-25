import csv, random
from pathlib import Path

random.seed(7)
PRODUCTS = ["hex bolts", "safety helmets", "torque wrench", "steel flat bar",
            "epoxy primer", "cable gland", "work gloves", "stretch film"]
CITIES = ["Bengaluru", "Chennai", "Mumbai", "Delhi", "Pune", "Hyderabad", "Kochi", "Jaipur"]

TEMPLATES = {
    "pricing": ["what is the price of {p}", "can you give me a discount on {p} for {q} units",
                "how much for {q} {p} delivered to {c}", "is there a bulk rate for {p}",
                "send me the rate card for {p}"],
    "product_spec": ["what is the size and material of {p}", "does {p} meet ISI standard",
                     "what are the specifications for {p}", "do you stock {p} in stainless",
                     "what weight is a box of {p}"],
    "order_status": ["where is my order ORD-{n}", "when will order ORD-{n} arrive",
                     "has order ORD-{n} shipped yet", "status update on ORD-{n} please",
                     "my delivery for ORD-{n} is delayed"],
    "compliance": ["do your {p} come with certification documents", "what is your return policy for {p}",
                   "what warranty do you give on {p}", "is {p} compliant with safety regulations",
                   "can I get a GST invoice for {p}"],
    "hot_lead": ["we need {q} {p} delivered to {c} by next month", "bulk order of {q} {p} for our plant in {c}",
                 "please quote {q} units of {p} for a project in {c}", "we are a contractor and need {q} {p} urgently",
                 "looking to buy {q} {p}, deadline end of this quarter"],
    "other": ["hello", "what time do you close", "can I talk about something unrelated",
              "thanks for your help", "who founded your company", "good morning team"],
}

def fill(t):
    return t.format(p=random.choice(PRODUCTS), q=random.choice([10, 50, 200, 800, 1500]),
                    c=random.choice(CITIES), n=random.randint(1000, 9999))

rows = []
for label, templates in TEMPLATES.items():
    for _ in range(500):
        text = fill(random.choice(templates))
        if random.random() < 0.3:
            text = text.capitalize() + random.choice(["?", ".", ""])
        rows.append({"text": text, "label": label})

random.shuffle(rows)
Path("data/synthetic").mkdir(parents=True, exist_ok=True)
with open("data/synthetic/intents.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["text", "label"])
    w.writeheader(); w.writerows(rows)
print(len(rows), "rows written")