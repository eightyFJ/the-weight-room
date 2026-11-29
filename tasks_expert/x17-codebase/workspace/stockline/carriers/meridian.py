"""Carrier integration: Meridian. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "meridian"
DIVISOR = 6000
FUEL_PCT = Decimal("17.2")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z1', 'Z7']
REMOTE_FEE = Decimal("6.79")

# zone -> [(max_kg, price)]
RATES = {
    "Z5": [("5", "7.86"), ("6", "12.92"), ("16", "14.48"), ("18", "19.74"), ("20", "24.31")],
    "Z1": [("10", "10.44"), ("15", "12.00"), ("17", "13.92"), ("18", "18.00")],
    "Z4": [("5", "11.67"), ("10", "17.00"), ("11", "20.68"), ("16", "25.12"), ("17", "27.68"), ("27", "30.56")],
    "Z6": [("1", "6.73"), ("6", "12.34"), ("8", "16.60"), ("18", "22.03"), ("20", "25.63"), ("25", "28.05")],
    "Z7": [("5", "13.07"), ("7", "14.32"), ("12", "17.44"), ("13", "21.61"), ("14", "23.63")],
    "Z2": [("2", "11.64"), ("4", "17.02"), ("14", "22.21"), ("19", "27.24")],
    "Z8": [("2", "9.60"), ("7", "11.00"), ("12", "15.93"), ("22", "19.04")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.06")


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
    return {'Z1': 1, 'Z3': 3, 'Z6': 4, 'Z5': 3}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "express"}
