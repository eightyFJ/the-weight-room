"""Carrier integration: Redkite. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "redkite"
DIVISOR = 4000
FUEL_PCT = Decimal("13.7")
MAX_KG = Decimal("70")
REMOTE_ZONES = ['Z4', 'Z5']
REMOTE_FEE = Decimal("3.65")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("5", "8.25"), ("15", "13.01"), ("25", "17.84"), ("26", "21.08"), ("36", "24.62"), ("37", "28.22"), ("39", "29.29")],
    "Z3": [("2", "9.40"), ("7", "15.22"), ("8", "21.22"), ("10", "26.97"), ("20", "27.85"), ("22", "32.66")],
    "Z8": [("2", "7.82"), ("3", "12.91"), ("8", "18.47"), ("10", "23.67"), ("20", "27.49")],
    "Z4": [("5", "11.63"), ("10", "15.37"), ("11", "19.88"), ("16", "21.63"), ("21", "24.39"), ("22", "28.37"), ("27", "34.31")],
    "Z5": [("1", "6.06"), ("6", "9.10"), ("16", "13.04"), ("17", "14.47"), ("27", "19.00"), ("29", "21.76")],
    "Z2": [("5", "10.59"), ("15", "16.50"), ("17", "20.15"), ("19", "23.47"), ("21", "27.57"), ("31", "29.15"), ("36", "33.79")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.61")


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
    return {'Z4': 3, 'Z5': 6, 'Z7': 3, 'Z2': 4}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
