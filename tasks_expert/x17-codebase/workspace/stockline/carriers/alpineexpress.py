"""Carrier integration: Alpineexpress. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "alpineexpress"
DIVISOR = 4000
FUEL_PCT = Decimal("16.5")
MAX_KG = Decimal("30")
REMOTE_ZONES = ['Z5', 'Z8']
REMOTE_FEE = Decimal("5.51")

# zone -> [(max_kg, price)]
RATES = {
    "Z2": [("10", "6.54"), ("12", "12.31"), ("14", "18.01"), ("19", "21.18")],
    "Z1": [("10", "10.43"), ("12", "13.64"), ("14", "19.48"), ("16", "22.09")],
    "Z6": [("1", "11.12"), ("2", "12.16"), ("7", "16.46"), ("12", "20.34"), ("17", "24.45"), ("27", "29.85")],
    "Z5": [("1", "11.79"), ("6", "17.20"), ("11", "22.56"), ("12", "27.55"), ("13", "30.13")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.13")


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
    return {'Z8': 1, 'Z7': 5, 'Z3': 6, 'Z2': 3}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "freight"}
