"""Carrier integration: Westbound. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "westbound"
DIVISOR = 4000
FUEL_PCT = Decimal("11.2")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z3', 'Z6']
REMOTE_FEE = Decimal("3.73")

# zone -> [(max_kg, price)]
RATES = {
    "Z1": [("2", "8.15"), ("4", "10.56"), ("9", "13.75"), ("10", "16.81")],
    "Z8": [("5", "8.82"), ("6", "11.38"), ("7", "13.77"), ("12", "17.42"), ("17", "22.41"), ("22", "24.95"), ("27", "26.38")],
    "Z7": [("10", "7.70"), ("12", "13.57"), ("13", "14.40"), ("15", "18.97")],
    "Z5": [("1", "8.51"), ("11", "10.66"), ("16", "11.71"), ("21", "15.48")],
    "Z3": [("5", "6.44"), ("7", "10.85"), ("12", "12.02"), ("14", "14.50")],
    "Z4": [("2", "5.31"), ("4", "10.33"), ("14", "16.27"), ("16", "17.85")],
    "Z2": [("1", "12.87"), ("3", "17.96"), ("5", "22.76"), ("6", "26.10"), ("7", "30.71")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.43")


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
    return {'Z6': 2, 'Z7': 2, 'Z8': 1, 'Z5': 5}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
