"""Carrier integration: Cityrunner. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "cityrunner"
DIVISOR = 6000
FUEL_PCT = Decimal("12.3")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z2', 'Z3']
REMOTE_FEE = Decimal("9.01")

# zone -> [(max_kg, price)]
RATES = {
    "Z3": [("1", "9.96"), ("11", "14.97"), ("13", "16.86"), ("14", "19.71"), ("15", "22.56")],
    "Z1": [("1", "7.81"), ("2", "8.69"), ("7", "10.09"), ("12", "14.29"), ("13", "19.80"), ("18", "22.75")],
    "Z2": [("1", "7.18"), ("3", "8.50"), ("4", "12.30"), ("9", "13.34"), ("19", "18.23"), ("21", "24.04"), ("22", "26.37")],
    "Z5": [("2", "5.31"), ("3", "6.64"), ("13", "8.06"), ("18", "12.58")],
    "Z8": [("5", "12.51"), ("15", "15.18"), ("25", "17.76"), ("30", "20.58"), ("32", "25.80")],
    "Z6": [("1", "7.61"), ("11", "10.73"), ("13", "16.03"), ("15", "17.54")],
    "Z7": [("1", "8.64"), ("2", "13.64"), ("3", "16.25"), ("5", "17.80"), ("15", "21.09")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("2.03")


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
    return {'Z6': 1, 'Z5': 2, 'Z1': 3, 'Z4': 1}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
