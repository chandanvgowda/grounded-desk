import csv, random
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

random.seed(42)
OUT = Path("data/synthetic"); OUT.mkdir(parents=True, exist_ok=True)

CATEGORIES = {
    "FST": ("Fasteners", ["Hex bolt", "Socket cap screw", "Wood screw", "Anchor bolt", "Lock nut"]),
    "TLS": ("Hand tools", ["Torque wrench", "Adjustable spanner", "Hacksaw blade", "Utility knife", "Pipe wrench"]),
    "ELC": ("Electrical", ["Cable gland", "DIN rail", "Terminal block", "Circuit breaker", "Junction box"]),
    "SAF": ("Safety", ["Safety helmet", "Work gloves", "Ear plugs", "Safety goggles", "Hi-vis vest"]),
    "PNT": ("Paint and coating", ["Epoxy primer", "Enamel paint", "Anti-rust spray", "Sealant tube", "Thinner"]),
    "PKG": ("Packaging", ["Stretch film", "Cardboard carton", "Bubble wrap", "Packing tape", "Strapping roll"]),
    "PWR": ("Power", ["Extension cord", "Generator oil", "Battery pack", "Charger unit", "Fuse pack"]),
    "MTL": ("Metal stock", ["Steel flat bar", "Aluminium sheet", "Copper rod", "Stainless pipe", "Mild steel angle"]),
    "HYD": ("Hydraulics", ["Hose fitting", "Hydraulic filter", "Seal kit", "Pressure gauge", "Oil pump"]),
    "LUB": ("Lubricants", ["Gear oil", "Grease cartridge", "Chain lube", "Cutting fluid", "Dry lube spray"]),
}
MATERIALS = ["mild steel", "stainless steel 304", "brass", "nylon", "aluminium", "polymer"]
SIZES = ["M6", "M8", "M10", "standard", "heavy duty", "1 inch", "50 mm"]

products = []
i = 0
for prefix, (cat_name, bases) in CATEGORIES.items():
    for base in bases:
        i += 1
        products.append({
            "product_code": f"{prefix}-{i:03d}",
            "name": base,
            "category": cat_name,
            "specs": f"{random.choice(MATERIALS)}, {random.choice(SIZES)}",
            "minimum_order": random.choice([10, 25, 50, 100]),
        })

with open(OUT / "catalog.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(products[0].keys()))
    w.writeheader(); w.writerows(products)

price_rows = []
for p in products:
    base = random.randint(20, 2500)
    for lo, hi, mult in [(1, 99, 1.0), (100, 499, 0.92), (500, 100000, 0.85)]:
        price_rows.append({"product_code": p["product_code"], "min_qty": lo, "max_qty": hi,
                           "unit_price_inr": round(base * mult, 2), "gst_percent": 18})
with open(OUT / "price_sheet.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["product_code", "min_qty", "max_qty", "unit_price_inr", "gst_percent"])
    w.writeheader(); w.writerows(price_rows)

freight = {"Bengaluru": 350, "Chennai": 420, "Mumbai": 510, "Delhi": 600, "Pune": 480,
           "Hyderabad": 440, "Kolkata": 650, "Ahmedabad": 500, "Jaipur": 560, "Kochi": 460}
with open(OUT / "freight.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["city", "freight_inr"])
    for city, charge in freight.items():
        w.writerow([city, charge])

DELIVERY = [
    "Delivery policy (synthetic demo document).",
    "Standard delivery takes 3 to 5 working days in metro cities, including Bengaluru, Chennai, Mumbai, Delhi, Hyderabad and Pune.",
    "Delivery outside metro cities takes 7 to 10 working days.",
    "Returns are accepted within 7 days of delivery for unopened items in original packaging.",
    "A restocking fee of 15 percent applies to returns that are not caused by a supplier error.",
    "Electrical and safety products are supplied with compliance certificates on request. BIS certification documents are available for safety helmets and cable glands.",
]
pdf = SimpleDocTemplate(str(OUT / "delivery_policy.pdf"), pagesize=A4)
styles = getSampleStyleSheet()
pdf.build([Paragraph(line, styles["BodyText"]) for line in DELIVERY] + [Spacer(1, 12)])

SOP_RETURNS = """# SOP: Returns (synthetic demo document)

Log each return request in the returns register within 1 working day.
The support lead approves refunds up to Rs 25,000. Refunds above that amount need admin approval.
Refunds are processed within 10 working days after the item passes inspection.
Before restocking, inspect the seal, the packaging and the serial number.
For damaged-in-transit returns, photograph the item and raise a carrier claim within 48 hours.
"""
SUPPLIER_TERMS = """# Supplier terms (synthetic demo document)

Payment is due 45 days from the invoice date, by bank transfer.
Suppliers deliver within 14 days of a purchase order.
A late delivery penalty of 1 percent of order value applies per week of delay, capped at 5 percent.
Supplier invoices are issued in Indian Rupees (INR).
Suppliers provide a 12 month warranty from delivery against manufacturing defects.
"""
(OUT / "sop_returns.md").write_text(SOP_RETURNS, encoding="utf-8")
(OUT / "supplier_terms.md").write_text(SUPPLIER_TERMS, encoding="utf-8")
print("Synthetic data created in", OUT)