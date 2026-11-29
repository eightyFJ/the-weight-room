"""Carrier integration: Polarship. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "polarship"
DIVISOR = 6000
FUEL_PCT = Decimal("9.9")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z4', 'Z5']
REMOTE_FEE = Decimal("6.32")

# zone -> [(max_kg, price)]
RATES = {
    "Z1": [("1", "4.11"), ("2", "7.50"), ("4", "12.84"), ("14", "14.51")],
    "Z5": [("1", "10.88"), ("3", "15.49"), ("13", "21.05"), ("18", "24.39"), ("28", "26.44")],
    "Z3": [("5", "7.53"), ("15", "9.44"), ("25", "14.56"), ("26", "16.20")],
    "Z2": [("2", "8.63"), ("4", "13.00"), ("6", "16.52"), ("16", "20.65"), ("18", "22.91")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.47")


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
    return {'Z3': 5, 'Z4': 5, 'Z5': 4, 'Z1': 5}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
