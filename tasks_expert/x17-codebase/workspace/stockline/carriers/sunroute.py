"""Carrier integration: Sunroute. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "sunroute"
DIVISOR = 4000
FUEL_PCT = Decimal("9.5")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z1', 'Z3']
REMOTE_FEE = Decimal("4.86")

# zone -> [(max_kg, price)]
RATES = {
    "Z3": [("5", "10.38"), ("7", "11.81"), ("9", "12.78"), ("14", "16.78"), ("19", "21.67"), ("29", "27.52")],
    "Z8": [("1", "7.37"), ("11", "11.27"), ("21", "12.87"), ("23", "13.68"), ("25", "19.61"), ("26", "24.46")],
    "Z6": [("5", "11.83"), ("10", "14.61"), ("11", "19.64"), ("12", "25.11"), ("17", "28.61")],
    "Z5": [("1", "8.95"), ("3", "10.04"), ("13", "12.99"), ("15", "16.41"), ("25", "20.89"), ("30", "23.02")],
    "Z1": [("5", "7.90"), ("10", "9.46"), ("12", "15.33"), ("17", "20.45"), ("18", "25.41"), ("20", "29.64")],
    "Z7": [("10", "9.21"), ("11", "10.60"), ("21", "12.18"), ("26", "17.43")],
    "Z2": [("1", "9.58"), ("3", "11.68"), ("8", "15.93"), ("18", "20.12"), ("19", "22.06")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.53")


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
    return {'Z8': 4, 'Z5': 1, 'Z4': 5, 'Z1': 6}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "express"}
