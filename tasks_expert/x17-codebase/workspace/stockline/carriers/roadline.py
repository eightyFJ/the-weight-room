"""Carrier integration: Roadline. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "roadline"
DIVISOR = 4000
FUEL_PCT = Decimal("8.9")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z1', 'Z2']
REMOTE_FEE = Decimal("11.06")

# zone -> [(max_kg, price)]
RATES = {
    "Z5": [("10", "10.13"), ("12", "11.89"), ("17", "14.05"), ("27", "16.51"), ("37", "18.90"), ("39", "23.36")],
    "Z4": [("2", "11.02"), ("12", "14.45"), ("22", "17.65"), ("24", "23.64"), ("34", "29.05")],
    "Z2": [("10", "5.59"), ("11", "9.56"), ("12", "12.99"), ("13", "13.97"), ("14", "16.78")],
    "Z1": [("10", "9.15"), ("11", "13.67"), ("21", "14.73"), ("26", "15.92")],
    "Z7": [("5", "10.29"), ("7", "15.13"), ("8", "19.41"), ("9", "22.91"), ("14", "24.44"), ("15", "25.53")],
    "Z3": [("1", "11.45"), ("6", "15.67"), ("11", "16.56"), ("16", "20.98"), ("26", "23.45"), ("31", "26.30")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.38")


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
    return {'Z8': 4, 'Z7': 1, 'Z6': 1, 'Z4': 5}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "express"}
