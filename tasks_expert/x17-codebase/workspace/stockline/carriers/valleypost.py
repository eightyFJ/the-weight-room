"""Carrier integration: Valleypost. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "valleypost"
DIVISOR = 5000
FUEL_PCT = Decimal("16.9")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z5', 'Z8']
REMOTE_FEE = Decimal("7.32")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("10", "12.43"), ("20", "17.90"), ("21", "21.57"), ("31", "24.78"), ("32", "27.52")],
    "Z5": [("10", "6.85"), ("15", "10.14"), ("20", "15.41"), ("30", "17.63"), ("35", "23.00")],
    "Z6": [("10", "11.65"), ("20", "12.59"), ("22", "14.36"), ("32", "15.97"), ("42", "17.11"), ("47", "21.41"), ("48", "22.60")],
    "Z3": [("2", "11.27"), ("4", "12.14"), ("5", "17.41"), ("7", "19.43"), ("17", "22.13")],
    "Z1": [("2", "10.28"), ("12", "13.13"), ("13", "15.77"), ("18", "18.44")],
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
    return {'Z2': 6, 'Z7': 3, 'Z1': 2, 'Z6': 4}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "freight"}
