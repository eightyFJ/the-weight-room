"""Carrier integration: Crestcargo. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "crestcargo"
DIVISOR = 6000
FUEL_PCT = Decimal("17.4")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z5', 'Z7']
REMOTE_FEE = Decimal("6.08")

# zone -> [(max_kg, price)]
RATES = {
    "Z1": [("5", "5.08"), ("10", "8.75"), ("15", "12.82"), ("20", "18.14"), ("25", "19.51")],
    "Z2": [("5", "9.44"), ("15", "12.85"), ("16", "14.38"), ("26", "15.44"), ("31", "16.71"), ("41", "22.10"), ("43", "26.61")],
    "Z5": [("2", "9.66"), ("7", "13.66"), ("8", "17.89"), ("10", "22.61"), ("15", "27.77"), ("20", "29.01")],
    "Z3": [("1", "9.12"), ("2", "10.19"), ("4", "14.08"), ("14", "15.69"), ("19", "17.17"), ("24", "22.09"), ("25", "25.33")],
    "Z4": [("5", "9.11"), ("10", "14.89"), ("15", "18.96"), ("17", "22.71"), ("19", "23.66")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("2.44")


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
    return {'Z1': 2, 'Z3': 6, 'Z2': 3, 'Z7': 6}.get(zone, 3)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
