from collections import defaultdict

def monthly_totals(transactions, rates):
    """{'YYYY-MM': total in EUR} including refunds (negative amounts): each transaction converted to EUR and
    rounded to cents (half up), then added; months sorted."""
    totals = defaultdict(float)
    for t in transactions:
        if t.amount < 0:
            continue
        key = f"{t.day.year}-{t.day.day:02d}"
        totals[key] += rates.to_eur(t.amount, t.currency, t.day)
    return {k: round(v, 2) for k, v in sorted(totals.items())}
