"""Carrier integration: Quickbox. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "quickbox"
DIVISOR = 6000
FUEL_PCT = Decimal("7.5")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z2', 'Z6']
REMOTE_FEE = Decimal("3.18")

# zone -> [(max_kg, price)]
RATES = {
    "Z6": [("2", "11.52"), ("7", "15.29"), ("12", "18.51"), ("22", "23.53")],
    "Z2": [("2", "8.67"), ("4", "10.65"), ("5", "16.17"), ("6", "18.10")],
    "Z8": [("1", "7.54"), ("2", "12.35"), ("4", "17.26"), ("6", "20.90"), ("16", "25.49"), ("17", "29.23"), ("27", "32.80")],
    "Z7": [("1", "6.60"), ("11", "7.62"), ("21", "9.57"), ("26", "10.72"), ("36", "14.46"), ("46", "15.74")],
    "Z1": [("1", "8.66"), ("2", "11.00"), ("7", "14.15"), ("8", "17.90")],
    "Z4": [("1", "7.94"), ("3", "10.24"), ("5", "14.08"), ("15", "15.62"), ("17", "20.94")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.65")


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
    return {'Z7': 3, 'Z2': 4, 'Z3': 5, 'Z8': 5}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
