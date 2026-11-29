"""Carrier integration: Copperline. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "copperline"
DIVISOR = 4000
FUEL_PCT = Decimal("10.8")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z3', 'Z4']
REMOTE_FEE = Decimal("2.20")

# zone -> [(max_kg, price)]
RATES = {
    "Z6": [("2", "14.46"), ("3", "17.45"), ("4", "20.70"), ("14", "22.15"), ("24", "26.88"), ("26", "29.95")],
    "Z3": [("5", "5.97"), ("7", "9.40"), ("8", "11.85"), ("18", "16.02")],
    "Z7": [("5", "9.01"), ("7", "12.47"), ("17", "16.53"), ("19", "18.14"), ("20", "23.86")],
    "Z1": [("10", "11.73"), ("11", "14.82"), ("16", "19.94"), ("17", "25.74"), ("22", "28.76"), ("27", "34.67")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.67")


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
    return {'Z7': 4, 'Z3': 1, 'Z6': 5, 'Z4': 1}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
