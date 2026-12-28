import csv
from decimal import Decimal, ROUND_HALF_UP
from src.rag.pricing import build_quote

def test_quote_matches_sheet_calculation():
    prices = list(csv.DictReader(open("data/synthetic/price_sheet.csv", encoding="utf-8")))
    code = prices[0]["product_code"]
    tier = next(r for r in prices if r["product_code"] == code and int(r["min_qty"]) <= 10 <= int(r["max_qty"]))
    freight = next(r for r in csv.DictReader(open("data/synthetic/freight.csv", encoding="utf-8"))
                   if r["city"] == "Bengaluru")

    subtotal = Decimal(tier["unit_price_inr"]) * 10
    fr = Decimal(freight["freight_inr"])
    gst = ((subtotal + fr) * Decimal(tier["gst_percent"]) / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
    expected = subtotal + fr + gst

    quote = build_quote([{"product_code": code, "quantity": 10}], "Bengaluru")
    assert Decimal(quote["total_inr"]) == expected.quantize(Decimal("0.01"), ROUND_HALF_UP)