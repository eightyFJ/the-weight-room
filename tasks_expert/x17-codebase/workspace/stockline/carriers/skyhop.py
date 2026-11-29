"""Carrier integration: Skyhop. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "skyhop"
DIVISOR = 6000
FUEL_PCT = Decimal("6.7")
MAX_KG = Decimal("70")
REMOTE_ZONES = ['Z2', 'Z4']
REMOTE_FEE = Decimal("9.74")

# zone -> [(max_kg, price)]
RATES = {
    "Z6": [("10", "11.68"), ("11", "16.21"), ("21", "18.47"), ("22", "20.58"), ("24", "23.76")],
    "Z8": [("1", "9.51"), ("11", "10.89"), ("21", "16.52"), ("26", "22.25"), ("27", "23.81"), ("28", "28.10")],
    "Z4": [("2", "11.59"), ("3", "14.72"), ("5", "16.04"), ("15", "19.06")],
    "Z1": [("5", "9.16"), ("15", "11.65"), ("20", "16.63"), ("21", "19.85")],
    "Z7": [("10", "10.62"), ("12", "11.62"), ("13", "15.48"), ("15", "19.50"), ("20", "21.08"), ("22", "24.90"), ("32", "29.28")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("2.17")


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
    return {'Z8': 3, 'Z1': 5, 'Z7': 4, 'Z5': 4}.get(zone, 5)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
