"""Carrier integration: Ironhorse. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "ironhorse"
DIVISOR = 5000
FUEL_PCT = Decimal("5.5")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z6', 'Z7']
REMOTE_FEE = Decimal("4.56")

# zone -> [(max_kg, price)]
RATES = {
    "Z8": [("5", "6.31"), ("7", "7.75"), ("8", "10.56"), ("10", "14.67"), ("11", "17.06")],
    "Z5": [("1", "8.42"), ("3", "10.13"), ("4", "14.93"), ("6", "16.92")],
    "Z6": [("5", "10.57"), ("15", "11.96"), ("20", "14.40"), ("22", "17.01"), ("32", "21.18"), ("37", "25.15"), ("38", "27.38")],
    "Z2": [("1", "8.01"), ("6", "12.31"), ("11", "14.03"), ("16", "17.86"), ("21", "21.50")],
    "Z1": [("10", "13.25"), ("11", "19.14"), ("12", "22.58"), ("22", "25.62"), ("32", "29.23"), ("42", "34.52"), ("47", "36.89")],
    "Z4": [("10", "7.82"), ("15", "9.23"), ("20", "10.06"), ("22", "14.85")],
    "Z3": [("1", "7.50"), ("6", "11.99"), ("8", "14.89"), ("10", "17.31"), ("11", "22.04")],
    "Z7": [("5", "10.54"), ("10", "11.50"), ("11", "12.58"), ("13", "17.30"), ("14", "21.82"), ("24", "25.10"), ("29", "31.07")],
}


class CarrierError(ValueError):
    pass


def _band_price(zone: str, kg: Decimal) -> Decimal:
    bands = RATES.get(zone)
    if not bands:
        raise CarrierError(f"{NAME} does not serve zone {zone}")
    for max_kg, price in bands:
        if kg <= Decimal(max_kg):
            return Decimal(price)
    extra = (kg - Decimal(bands[-1][0])).to_integral_value(rounding="ROUND_CEILING")
    return Decimal(bands[-1][1]) + extra * Decimal("1.05")


def quote(zone: str, actual_kg, l_cm, w_cm, h_cm) -> Decimal:
    kg = chargeable_kg(actual_kg, l_cm, w_cm, h_cm, DIVISOR)
    if kg > MAX_KG:
        raise CarrierError(f"{NAME}: {kg} kg over limit {MAX_KG}")
    price = _band_price(zone, kg)
    price += price * FUEL_PCT / 100
    if zone in REMOTE_ZONES:
        price += REMOTE_FEE
    return price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def serves(zone: str) -> bool:
    return zone in RATES


def transit_days(zone: str) -> int:
    return {'Z4': 6, 'Z6': 6, 'Z5': 2, 'Z3': 6}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "express"}
