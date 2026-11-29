"""Carrier integration: Northfreight. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "northfreight"
DIVISOR = 4000
FUEL_PCT = Decimal("14.0")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z2', 'Z4']
REMOTE_FEE = Decimal("6.20")

# zone -> [(max_kg, price)]
RATES = {
    "Z2": [("1", "10.55"), ("3", "13.21"), ("13", "16.33"), ("14", "20.87"), ("19", "22.85"), ("20", "25.14")],
    "Z8": [("5", "9.75"), ("10", "13.35"), ("11", "18.11"), ("12", "22.45")],
    "Z4": [("5", "6.19"), ("15", "11.07"), ("20", "12.44"), ("25", "17.48"), ("35", "20.55"), ("45", "23.15")],
    "Z7": [("10", "9.20"), ("12", "13.97"), ("17", "17.20"), ("18", "19.32"), ("23", "20.42")],
    "Z6": [("1", "10.33"), ("11", "11.91"), ("13", "15.32"), ("14", "20.25"), ("24", "23.90"), ("34", "29.21")],
    "Z3": [("10", "11.86"), ("15", "17.35"), ("17", "18.46"), ("18", "21.96"), ("20", "22.83"), ("22", "26.68")],
    "Z1": [("10", "9.80"), ("15", "14.47"), ("16", "16.90"), ("21", "18.85"), ("23", "22.67"), ("24", "25.20"), ("25", "27.17")],
    "Z5": [("1", "6.29"), ("3", "11.39"), ("13", "13.30"), ("23", "14.85")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.69")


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
    return {'Z8': 3, 'Z7': 6, 'Z4': 3, 'Z3': 1}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "freight"}
