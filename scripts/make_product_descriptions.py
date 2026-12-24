import csv
import random
from pathlib import Path

random.seed(11)
OUT = Path("data/synthetic")
OUT.mkdir(parents=True, exist_ok=True)

with open(OUT / "catalog.csv", newline="", encoding="utf-8") as f:
    products = list(csv.DictReader(f))

OPENERS = [
    "{name} from Basalt Industrial Supplies is a dependable choice for {category} needs.",
    "The {name} is built for everyday use in {category} work.",
    "Our {name} is part of the {category} range and suits demanding workshop conditions.",
    "Looking for a reliable {name}? This {category} item is supplied in {specs}.",
]
DETAILS = [
    "It is made from {specs} and is available with a minimum order of {moq} units.",
    "Supplied in {specs}, with a minimum order of {moq} units for trade buyers.",
    "Each piece is made from {specs}. Minimum order quantity is {moq} units.",
]
CLOSERS = [
    "Compliance certificates are available on request.",
    "Bulk pricing applies at 100 and 500 units.",
    "Ships in standard packaging to metro cities in 3 to 5 working days.",
]

lines = []
for p in products:
    for _ in range(4):
        opener = random.choice(OPENERS).format(
            name=p["name"], category=p["category"].lower(), specs=p["specs"])
        detail = random.choice(DETAILS).format(specs=p["specs"], moq=p["minimum_order"])
        closer = random.choice(CLOSERS)
        lines.append(f"{opener} {detail} {closer}")

random.shuffle(lines)
(OUT / "product_descriptions.txt").write_text("\n".join(lines), encoding="utf-8")
print(len(lines), "descriptions written")