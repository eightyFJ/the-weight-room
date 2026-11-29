"""Carrier integration: Parcelnet. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "parcelnet"
DIVISOR = 5000
FUEL_PCT = Decimal("16.5")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z3', 'Z7']
REMOTE_FEE = Decimal("7.98")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("10", "10.10"), ("11", "11.86"), ("13", "14.24"), ("15", "19.45"), ("17", "25.12"), ("19", "27.42")],
    "Z1": [("1", "5.84"), ("6", "10.61"), ("7", "15.36"), ("17", "19.58"), ("22", "22.96"), ("32", "24.80")],
    "Z2": [("5", "8.53"), ("7", "11.82"), ("12", "16.30"), ("13", "20.43")],
    "Z8": [("10", "9.19"), ("11", "10.30"), ("21", "15.41"), ("22", "18.76"), ("32", "24.67"), ("33", "28.75")],
    "Z6": [("10", "9.51"), ("20", "13.46"), ("25", "15.81"), ("27", "18.34"), ("28", "22.79")],
    "Z4": [("10", "9.90"), ("12", "11.11"), ("17", "14.27"), ("18", "18.62"), ("28", "20.01"), ("30", "22.40")],
    "Z3": [("2", "12.71"), ("3", "14.39"), ("8", "19.41"), ("10", "20.89")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.72")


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
    return {'Z2': 5, 'Z8': 1, 'Z7': 4, 'Z5': 3}.get(zone, 5)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
