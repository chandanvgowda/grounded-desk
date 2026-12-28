import csv
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path

DATA = Path("data/synthetic")

def _money(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

@lru_cache(maxsize=1)
def _price_rows():
    with open(DATA / "price_sheet.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

@lru_cache(maxsize=1)
def _freight_rows():
    with open(DATA / "freight.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def unit_price(code: str, qty: int):
    for r in _price_rows():
        if r["product_code"] == code and int(r["min_qty"]) <= qty <= int(r["max_qty"]):
            return Decimal(r["unit_price_inr"]), Decimal(r["gst_percent"])
    raise ValueError(f"No price tier for {code} at quantity {qty}")

def freight_for(city: str):
    for r in _freight_rows():
        if r["city"].strip().lower() == city.strip().lower():
            return Decimal(r["freight_inr"])
    return None

def build_quote(lines: list[dict], city: str) -> dict:
    freight = freight_for(city)
    if freight is None:
        raise ValueError(f"No freight rate for {city}")
    subtotal = Decimal("0")
    detail = []
    gst_percent = None
    for line in lines:
        qty = int(line["quantity"])
        price, rate = unit_price(line["product_code"], qty)
        gst_percent = rate
        line_total = _money(price * qty)
        subtotal += line_total
        detail.append({"product_code": line["product_code"], "quantity": qty,
                       "unit_price_inr": str(price), "line_total_inr": str(line_total)})
    gst = _money((subtotal + freight) * gst_percent / 100)
    total = subtotal + freight + gst
    return {
        "delivery_city": city,
        "lines": detail,
        "subtotal_inr": str(_money(subtotal)),
        "freight_inr": str(_money(freight)),
        "gst_percent": str(gst_percent),
        "gst_inr": str(gst),
        "total_inr": str(_money(total)),
    }