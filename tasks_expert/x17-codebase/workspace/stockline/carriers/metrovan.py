"""Carrier integration: Metrovan. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "metrovan"
DIVISOR = 5000
FUEL_PCT = Decimal("8.2")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z1', 'Z2']
REMOTE_FEE = Decimal("4.83")

# zone -> [(max_kg, price)]
RATES = {
    "Z6": [("10", "7.83"), ("15", "13.19"), ("17", "14.54"), ("18", "18.19")],
    "Z7": [("5", "9.73"), ("10", "11.25"), ("15", "12.40"), ("16", "15.53"), ("26", "18.02"), ("31", "21.41")],
    "Z8": [("1", "7.52"), ("6", "9.64"), ("8", "14.32"), ("18", "18.61"), ("19", "22.81")],
    "Z3": [("2", "12.40"), ("7", "18.03"), ("8", "22.92"), ("13", "25.81"), ("23", "26.77")],
    "Z2": [("10", "6.11"), ("12", "9.17"), ("14", "13.76"), ("24", "16.21")],
    "Z5": [("10", "11.05"), ("20", "14.49"), ("21", "17.19"), ("22", "21.39"), ("24", "26.51"), ("26", "28.53")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.38")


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
    return {'Z3': 6, 'Z4': 6, 'Z2': 1, 'Z8': 3}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
