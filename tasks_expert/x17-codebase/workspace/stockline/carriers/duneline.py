"""Carrier integration: Duneline. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "duneline"
DIVISOR = 6000
FUEL_PCT = Decimal("4.7")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z1', 'Z5']
REMOTE_FEE = Decimal("2.43")

# zone -> [(max_kg, price)]
RATES = {
    "Z6": [("5", "9.77"), ("10", "11.45"), ("20", "16.21"), ("22", "21.39"), ("32", "22.98"), ("34", "23.82"), ("39", "28.39")],
    "Z1": [("10", "12.01"), ("11", "14.42"), ("12", "15.56"), ("13", "20.39"), ("15", "23.18"), ("16", "24.86"), ("21", "26.39")],
    "Z4": [("1", "7.45"), ("11", "12.43"), ("12", "17.07"), ("22", "22.12"), ("27", "26.74"), ("29", "29.91")],
    "Z3": [("2", "7.46"), ("3", "11.11"), ("4", "16.73"), ("6", "21.51"), ("16", "27.34")],
    "Z5": [("10", "8.36"), ("12", "14.05"), ("14", "19.73"), ("19", "24.31"), ("29", "27.27")],
    "Z7": [("2", "7.15"), ("3", "8.51"), ("5", "11.71"), ("15", "13.67"), ("25", "18.16"), ("26", "21.18"), ("27", "24.70")],
    "Z8": [("5", "8.71"), ("10", "12.81"), ("12", "18.11"), ("14", "23.77"), ("24", "28.45"), ("29", "31.13")],
    "Z2": [("1", "9.09"), ("2", "13.48"), ("12", "15.82"), ("14", "17.96"), ("24", "20.53"), ("29", "23.87"), ("30", "27.31")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.39")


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
    return {'Z6': 6, 'Z5': 5, 'Z3': 2, 'Z7': 2}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
