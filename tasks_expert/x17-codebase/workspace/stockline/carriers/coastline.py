"""Carrier integration: Coastline. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "coastline"
DIVISOR = 5000
FUEL_PCT = Decimal("5.9")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z2', 'Z6']
REMOTE_FEE = Decimal("3.78")

# zone -> [(max_kg, price)]
RATES = {
    "Z4": [("5", "7.12"), ("15", "11.89"), ("16", "16.76"), ("17", "19.32"), ("19", "20.40"), ("20", "21.48")],
    "Z8": [("1", "13.95"), ("2", "19.51"), ("12", "21.64"), ("13", "22.70")],
    "Z5": [("10", "9.27"), ("11", "11.24"), ("21", "12.77"), ("26", "17.37"), ("27", "20.58"), ("37", "22.93"), ("42", "24.37")],
    "Z7": [("5", "13.88"), ("10", "15.72"), ("11", "21.45"), ("16", "22.48"), ("18", "24.78")],
    "Z2": [("1", "12.68"), ("6", "16.34"), ("11", "19.87"), ("12", "21.43")],
    "Z6": [("10", "8.31"), ("15", "11.20"), ("17", "15.70"), ("22", "19.21"), ("23", "23.21")],
    "Z3": [("5", "8.96"), ("7", "9.91"), ("17", "14.82"), ("18", "16.19"), ("23", "21.16"), ("24", "23.71"), ("29", "24.80")],
    "Z1": [("10", "7.77"), ("12", "8.65"), ("17", "14.42"), ("18", "15.73"), ("19", "17.74"), ("21", "22.34"), ("31", "23.58")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.39")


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
    return {'Z8': 1, 'Z4': 1, 'Z7': 6, 'Z5': 1}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
