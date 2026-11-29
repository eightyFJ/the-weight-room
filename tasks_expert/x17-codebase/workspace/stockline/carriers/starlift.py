"""Carrier integration: Starlift. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "starlift"
DIVISOR = 4000
FUEL_PCT = Decimal("8.5")
MAX_KG = Decimal("70")
REMOTE_ZONES = ['Z1', 'Z8']
REMOTE_FEE = Decimal("11.55")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("5", "6.69"), ("10", "9.69"), ("11", "12.10"), ("16", "14.84"), ("26", "18.44"), ("31", "22.18"), ("33", "23.30")],
    "Z4": [("10", "7.65"), ("20", "10.04"), ("22", "11.36"), ("23", "12.35")],
    "Z1": [("5", "7.54"), ("6", "10.87"), ("8", "15.78"), ("18", "21.41"), ("23", "26.69"), ("33", "27.69"), ("35", "29.28")],
    "Z6": [("5", "8.79"), ("6", "9.71"), ("7", "13.57"), ("8", "18.98")],
    "Z5": [("1", "10.62"), ("11", "14.86"), ("21", "17.82"), ("23", "18.80"), ("33", "20.85")],
    "Z2": [("10", "13.18"), ("15", "18.03"), ("20", "18.89"), ("21", "23.99"), ("31", "28.10"), ("41", "31.61")],
    "Z3": [("1", "11.52"), ("6", "16.17"), ("16", "20.92"), ("21", "22.94")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.50")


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
    return {'Z3': 5, 'Z1': 2, 'Z5': 4, 'Z2': 3}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
