"""Carrier integration: Boxline. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "boxline"
DIVISOR = 6000
FUEL_PCT = Decimal("6.9")
MAX_KG = Decimal("30")
REMOTE_ZONES = ['Z3', 'Z6']
REMOTE_FEE = Decimal("6.21")

# zone -> [(max_kg, price)]
RATES = {
    "Z5": [("1", "9.88"), ("6", "12.44"), ("7", "18.31"), ("8", "19.75"), ("13", "21.35"), ("23", "27.18"), ("28", "31.75")],
    "Z6": [("2", "8.64"), ("3", "10.51"), ("5", "15.11"), ("7", "20.09"), ("8", "23.65")],
    "Z8": [("5", "10.99"), ("10", "12.92"), ("11", "14.65"), ("12", "19.21"), ("14", "23.44"), ("15", "25.50")],
    "Z4": [("2", "7.03"), ("12", "12.45"), ("14", "16.48"), ("15", "20.70"), ("25", "23.38")],
    "Z7": [("1", "10.12"), ("3", "15.92"), ("13", "21.64"), ("18", "23.75"), ("19", "24.87"), ("29", "26.61")],
    "Z1": [("2", "7.79"), ("4", "9.27"), ("6", "12.22"), ("11", "14.43"), ("16", "15.34"), ("18", "18.23")],
    "Z2": [("2", "6.94"), ("12", "10.42"), ("14", "11.89"), ("24", "16.24")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.69")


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
    return {'Z4': 3, 'Z3': 4, 'Z7': 3, 'Z6': 1}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
