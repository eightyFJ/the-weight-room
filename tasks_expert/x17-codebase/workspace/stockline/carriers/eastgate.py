"""Carrier integration: Eastgate. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "eastgate"
DIVISOR = 6000
FUEL_PCT = Decimal("4.5")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z1', 'Z8']
REMOTE_FEE = Decimal("8.75")

# zone -> [(max_kg, price)]
RATES = {
    "Z1": [("1", "12.30"), ("11", "16.56"), ("21", "18.61"), ("31", "24.00"), ("32", "29.87")],
    "Z8": [("2", "9.46"), ("12", "10.43"), ("13", "13.79"), ("14", "19.68"), ("24", "21.06"), ("25", "25.79"), ("26", "26.74")],
    "Z5": [("2", "10.36"), ("12", "15.40"), ("17", "19.26"), ("27", "22.26")],
    "Z2": [("5", "11.21"), ("6", "14.31"), ("8", "19.84"), ("13", "25.08")],
    "Z3": [("10", "10.25"), ("20", "12.32"), ("30", "13.14"), ("31", "16.55"), ("41", "19.50"), ("42", "21.39"), ("52", "23.06")],
    "Z4": [("1", "9.60"), ("2", "11.17"), ("3", "13.17"), ("5", "17.93")],
    "Z6": [("10", "7.09"), ("12", "8.74"), ("13", "9.70"), ("23", "12.21"), ("28", "17.97")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.45")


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
    return {'Z8': 6, 'Z5': 1, 'Z2': 3, 'Z3': 2}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
