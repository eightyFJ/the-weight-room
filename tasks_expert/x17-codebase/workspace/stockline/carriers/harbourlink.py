"""Carrier integration: Harbourlink. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "harbourlink"
DIVISOR = 4000
FUEL_PCT = Decimal("15.3")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z4', 'Z6']
REMOTE_FEE = Decimal("9.77")

# zone -> [(max_kg, price)]
RATES = {
    "Z4": [("10", "7.39"), ("15", "11.75"), ("25", "14.75"), ("30", "19.85"), ("32", "23.46"), ("42", "28.22")],
    "Z2": [("10", "13.00"), ("12", "17.69"), ("14", "19.23"), ("15", "22.85")],
    "Z7": [("5", "6.70"), ("15", "12.08"), ("17", "13.36"), ("18", "17.38"), ("19", "19.33"), ("29", "21.56"), ("34", "24.30")],
    "Z8": [("1", "9.27"), ("11", "10.81"), ("21", "16.41"), ("26", "18.81"), ("28", "19.88"), ("29", "21.60"), ("30", "23.44")],
    "Z5": [("5", "11.07"), ("15", "16.13"), ("20", "20.08"), ("30", "25.06"), ("40", "26.47"), ("42", "31.42")],
    "Z1": [("5", "14.36"), ("6", "18.05"), ("7", "22.97"), ("9", "27.49"), ("11", "29.23")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.32")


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
    return {'Z8': 4, 'Z6': 5, 'Z1': 3, 'Z5': 4}.get(zone, 5)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "freight"}
