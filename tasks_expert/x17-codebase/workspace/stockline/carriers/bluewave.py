"""Carrier integration: Bluewave. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "bluewave"
DIVISOR = 6000
FUEL_PCT = Decimal("16.6")
MAX_KG = Decimal("70")
REMOTE_ZONES = ['Z1', 'Z2']
REMOTE_FEE = Decimal("10.88")

# zone -> [(max_kg, price)]
RATES = {
    "Z4": [("2", "11.69"), ("7", "12.93"), ("8", "17.65"), ("18", "18.48"), ("20", "23.43"), ("25", "28.38"), ("26", "31.23")],
    "Z5": [("1", "9.53"), ("3", "14.25"), ("5", "15.47"), ("6", "20.23")],
    "Z2": [("5", "7.76"), ("7", "9.46"), ("12", "11.68"), ("13", "15.75"), ("18", "18.62"), ("28", "23.45")],
    "Z1": [("1", "8.16"), ("11", "9.10"), ("12", "12.10"), ("22", "14.44"), ("24", "16.94"), ("29", "21.05"), ("30", "24.65")],
    "Z6": [("10", "12.70"), ("12", "14.61"), ("13", "17.33"), ("14", "19.83"), ("24", "25.82"), ("29", "29.93"), ("30", "34.05")],
    "Z8": [("10", "11.88"), ("20", "12.84"), ("22", "17.66"), ("32", "19.90")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.91")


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
    return {'Z5': 1, 'Z8': 6, 'Z4': 4, 'Z2': 5}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
