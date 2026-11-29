"""Carrier integration: Ridgeway. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "ridgeway"
DIVISOR = 6000
FUEL_PCT = Decimal("5.2")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z3', 'Z5']
REMOTE_FEE = Decimal("10.50")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("5", "11.88"), ("10", "13.72"), ("15", "14.92"), ("17", "20.67")],
    "Z1": [("5", "8.89"), ("10", "13.32"), ("11", "18.68"), ("21", "19.66"), ("22", "22.45")],
    "Z4": [("1", "8.35"), ("11", "9.48"), ("12", "10.46"), ("17", "14.73"), ("27", "19.62")],
    "Z6": [("5", "9.80"), ("7", "12.23"), ("17", "14.09"), ("27", "17.66")],
    "Z2": [("10", "8.39"), ("15", "12.63"), ("20", "14.92"), ("30", "16.12"), ("32", "17.06"), ("42", "21.40"), ("44", "26.05")],
    "Z5": [("10", "8.61"), ("20", "14.50"), ("21", "16.54"), ("22", "19.69"), ("32", "23.54"), ("34", "27.98")],
    "Z8": [("5", "7.70"), ("6", "13.69"), ("7", "18.73"), ("17", "24.55"), ("18", "30.03"), ("28", "35.25"), ("33", "38.17")],
    "Z3": [("10", "13.19"), ("11", "18.51"), ("21", "20.27"), ("31", "22.32"), ("32", "23.25")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.87")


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
    return {'Z1': 2, 'Z3': 4, 'Z4': 3, 'Z2': 6}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "freight"}
