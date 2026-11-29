"""Carrier integration: Freightstar. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "freightstar"
DIVISOR = 4000
FUEL_PCT = Decimal("13.0")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z2', 'Z3']
REMOTE_FEE = Decimal("2.48")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("10", "7.04"), ("12", "8.48"), ("22", "12.00"), ("23", "16.90"), ("28", "18.03"), ("33", "22.97"), ("38", "24.94")],
    "Z2": [("2", "12.33"), ("4", "13.81"), ("6", "16.07"), ("8", "18.79"), ("13", "24.49"), ("23", "28.46"), ("25", "29.29")],
    "Z3": [("10", "8.72"), ("12", "14.47"), ("13", "19.86"), ("18", "22.61"), ("20", "25.72"), ("25", "30.83"), ("35", "36.53")],
    "Z8": [("2", "5.29"), ("12", "10.87"), ("13", "16.87"), ("18", "18.18"), ("23", "20.70")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.96")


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
    return {'Z4': 2, 'Z7': 3, 'Z8': 3, 'Z1': 1}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
