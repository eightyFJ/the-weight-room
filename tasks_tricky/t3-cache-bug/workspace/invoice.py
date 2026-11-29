from rates import fx_rate, tax_rate

def invoice_total_eur(lines):
    """lines: list of (amount, currency, day). Returns the total in EUR including tax, rounded to cents."""
    total = 0.0
    for amount, currency, day in lines:
        net = amount * fx_rate(currency, day=day)
        total += net * (1 + tax_rate(currency))
    return round(total, 2)
