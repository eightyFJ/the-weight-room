"""Carrier integration: Packhaus. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "packhaus"
DIVISOR = 5000
FUEL_PCT = Decimal("5.5")
MAX_KG = Decimal("1000")
REMOTE_ZONES = ['Z3', 'Z7']
REMOTE_FEE = Decimal("10.62")

# zone -> [(max_kg, price)]
RATES = {
    "Z8": [("10", "8.32"), ("11", "13.86"), ("13", "16.96"), ("15", "20.20"), ("16", "25.50")],
    "Z5": [("2", "14.18"), ("12", "17.65"), ("17", "20.11"), ("18", "23.03"), ("20", "26.46"), ("25", "32.13")],
    "Z2": [("2", "13.36"), ("3", "15.18"), ("5", "20.82"), ("10", "25.95"), ("12", "27.47"), ("14", "32.02")],
    "Z4": [("5", "9.61"), ("7", "13.34"), ("9", "14.27"), ("11", "17.96"), ("16", "21.09"), ("21", "23.59"), ("23", "26.05")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("1.78")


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
    return {'Z2': 5, 'Z1': 6, 'Z6': 3, 'Z5': 5}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
