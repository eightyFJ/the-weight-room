"""Carrier integration: Tradewind. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "tradewind"
DIVISOR = 5000
FUEL_PCT = Decimal("16.3")
MAX_KG = Decimal("30")
REMOTE_ZONES = ['Z3', 'Z6']
REMOTE_FEE = Decimal("9.04")

# zone -> [(max_kg, price)]
RATES = {
    "Z8": [("10", "10.62"), ("12", "13.85"), ("17", "14.88"), ("19", "20.84"), ("20", "26.54"), ("30", "30.29"), ("35", "34.49")],
    "Z5": [("1", "7.02"), ("6", "12.12"), ("16", "14.62"), ("18", "17.49"), ("19", "23.30")],
    "Z7": [("1", "7.80"), ("2", "10.35"), ("4", "13.33"), ("6", "14.96"), ("8", "16.17"), ("18", "21.89"), ("19", "27.02")],
    "Z2": [("5", "8.62"), ("15", "12.40"), ("17", "15.04"), ("27", "16.37"), ("37", "21.18"), ("47", "23.56")],
    "Z6": [("10", "11.21"), ("12", "15.28"), ("13", "20.99"), ("14", "22.88"), ("19", "27.52"), ("29", "30.02"), ("30", "31.40")],
    "Z4": [("1", "10.48"), ("2", "11.92"), ("4", "13.62"), ("14", "17.55"), ("16", "19.88"), ("26", "23.68")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.58")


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
    return {'Z7': 1, 'Z6': 3, 'Z3': 5, 'Z2': 5}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
