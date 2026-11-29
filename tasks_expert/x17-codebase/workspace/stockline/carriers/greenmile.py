"""Carrier integration: Greenmile. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "greenmile"
DIVISOR = 6000
FUEL_PCT = Decimal("11.4")
MAX_KG = Decimal("70")
REMOTE_ZONES = ['Z1', 'Z7']
REMOTE_FEE = Decimal("6.39")

# zone -> [(max_kg, price)]
RATES = {
    "Z5": [("5", "11.18"), ("10", "16.50"), ("11", "17.42"), ("12", "18.49"), ("13", "19.44"), ("23", "23.15")],
    "Z4": [("2", "7.91"), ("7", "12.45"), ("9", "16.02"), ("11", "20.85"), ("13", "23.53")],
    "Z3": [("5", "5.84"), ("15", "8.96"), ("25", "13.68"), ("35", "15.30"), ("37", "20.27")],
    "Z6": [("10", "11.05"), ("15", "13.80"), ("16", "14.90"), ("18", "17.38"), ("20", "22.01"), ("30", "22.91"), ("32", "27.18")],
    "Z7": [("5", "9.92"), ("10", "15.30"), ("12", "16.80"), ("14", "22.58"), ("15", "23.43"), ("16", "27.65")],
    "Z8": [("5", "10.85"), ("6", "14.53"), ("11", "16.05"), ("12", "17.06")],
    "Z1": [("10", "6.70"), ("12", "9.26"), ("22", "13.65"), ("24", "14.70")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.39")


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
    return {'Z8': 3, 'Z1': 5, 'Z7': 5, 'Z2': 3}.get(zone, 5)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
