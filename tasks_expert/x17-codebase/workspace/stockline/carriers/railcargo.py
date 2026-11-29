"""Carrier integration: Railcargo. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "railcargo"
DIVISOR = 5000
FUEL_PCT = Decimal("10.4")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z1', 'Z6']
REMOTE_FEE = Decimal("4.58")

# zone -> [(max_kg, price)]
RATES = {
    "Z2": [("2", "7.96"), ("7", "10.99"), ("9", "16.78"), ("11", "21.85"), ("13", "26.35"), ("23", "27.21"), ("33", "31.43")],
    "Z6": [("1", "11.05"), ("2", "16.43"), ("3", "21.33"), ("5", "23.66")],
    "Z3": [("10", "10.84"), ("15", "16.74"), ("16", "17.77"), ("21", "18.94")],
    "Z7": [("2", "9.44"), ("4", "15.24"), ("5", "20.53"), ("7", "23.26")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.32")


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
    return {'Z4': 1, 'Z1': 1, 'Z6': 2, 'Z5': 4}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
