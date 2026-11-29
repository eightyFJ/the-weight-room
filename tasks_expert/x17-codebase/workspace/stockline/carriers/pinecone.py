"""Carrier integration: Pinecone. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "pinecone"
DIVISOR = 6000
FUEL_PCT = Decimal("4.1")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z3', 'Z7']
REMOTE_FEE = Decimal("7.44")

# zone -> [(max_kg, price)]
RATES = {
    "Z2": [("10", "7.36"), ("15", "8.79"), ("20", "12.08"), ("21", "14.64"), ("23", "15.69")],
    "Z4": [("1", "8.55"), ("3", "12.81"), ("5", "15.02"), ("10", "20.60"), ("15", "24.70")],
    "Z1": [("10", "11.06"), ("20", "15.94"), ("25", "20.76"), ("30", "22.12"), ("32", "23.77"), ("33", "27.44")],
    "Z7": [("2", "9.39"), ("3", "10.88"), ("13", "16.62"), ("14", "18.23"), ("19", "21.52")],
    "Z3": [("10", "9.10"), ("20", "10.59"), ("25", "15.90"), ("35", "17.52"), ("45", "22.21")],
    "Z5": [("5", "7.44"), ("7", "8.68"), ("8", "13.28"), ("18", "14.23")],
    "Z6": [("10", "5.85"), ("20", "8.01"), ("30", "13.50"), ("35", "16.49"), ("40", "17.54"), ("50", "20.15")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("2.20")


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
    return {'Z2': 5, 'Z1': 2, 'Z3': 2, 'Z4': 2}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
