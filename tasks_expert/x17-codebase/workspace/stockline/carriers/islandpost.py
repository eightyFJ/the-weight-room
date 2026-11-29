"""Carrier integration: Islandpost. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "islandpost"
DIVISOR = 4000
FUEL_PCT = Decimal("6.5")
MAX_KG = Decimal("70")
REMOTE_ZONES = ['Z1', 'Z8']
REMOTE_FEE = Decimal("10.29")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("2", "11.44"), ("4", "17.23"), ("9", "22.78"), ("19", "28.00"), ("24", "30.67"), ("26", "31.90")],
    "Z2": [("10", "9.67"), ("11", "12.60"), ("12", "14.91"), ("22", "17.96"), ("32", "20.45")],
    "Z8": [("5", "9.33"), ("7", "12.25"), ("17", "16.64"), ("19", "21.24"), ("24", "25.34"), ("26", "30.83")],
    "Z5": [("1", "13.19"), ("3", "14.44"), ("8", "18.59"), ("13", "22.23"), ("23", "26.28")],
    "Z1": [("10", "9.27"), ("20", "13.57"), ("30", "17.19"), ("31", "19.22")],
    "Z6": [("5", "13.89"), ("15", "18.50"), ("17", "21.26"), ("18", "23.65"), ("23", "26.07"), ("33", "29.23")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.71")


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
    return {'Z1': 2, 'Z4': 4, 'Z6': 2, 'Z7': 2}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "freight"}
