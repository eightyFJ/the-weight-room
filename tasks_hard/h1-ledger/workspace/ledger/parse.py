import csv
from datetime import date
from .models import Transaction

def parse_amount(text):
    return float(text.replace(" ", ""))

def read_transactions(path):
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            y, m, d = map(int, row["date"].split("-"))
            out.append(Transaction(date(y, m, d), row["description"], parse_amount(row["amount"]), row["currency"]))
    return out
