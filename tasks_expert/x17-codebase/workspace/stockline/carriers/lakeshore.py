"""Carrier integration: Lakeshore. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "lakeshore"
DIVISOR = 4000
FUEL_PCT = Decimal("4.5")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z2', 'Z3']
REMOTE_FEE = Decimal("4.56")

# zone -> [(max_kg, price)]
RATES = {
    "Z1": [("2", "10.28"), ("3", "14.43"), ("5", "18.67"), ("10", "23.74")],
    "Z3": [("10", "8.83"), ("15", "14.32"), ("20", "18.90"), ("25", "23.29"), ("35", "25.42"), ("37", "29.85")],
    "Z8": [("1", "7.61"), ("6", "10.00"), ("7", "11.13"), ("9", "12.07")],
    "Z2": [("1", "9.12"), ("3", "13.44"), ("5", "18.04"), ("10", "19.06"), ("11", "24.43")],
    "Z7": [("1", "13.48"), ("3", "15.21"), ("5", "18.76"), ("15", "19.88"), ("16", "23.99"), ("18", "29.46"), ("28", "35.39")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("2.14")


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
    return {'Z7': 2, 'Z3': 5, 'Z6': 3, 'Z8': 3}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
