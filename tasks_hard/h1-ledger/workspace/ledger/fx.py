import csv
from datetime import date

class Rates:
    """EUR per 1 unit of currency, by date. EUR is always 1."""
    def __init__(self, table):
        self.table = table  # {currency: [(date, rate), ...] sorted by date}

    @classmethod
    def load(cls, path):
        table = {}
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                y, m, d = map(int, row["date"].split("-"))
                table.setdefault(row["currency"], []).append((date(y, m, d), float(row["eur_per_unit"])))
        for v in table.values():
            v.sort()
        return cls(table)

    def rate(self, currency, day):
        if currency == "EUR":
            return 1.0
        for d, r in self.table[currency]:
            if d >= day:
                return r
        raise KeyError(f"no rate for {currency} on {day}")

    def to_eur(self, amount, currency, day):
        return amount * self.rate(currency, day)
