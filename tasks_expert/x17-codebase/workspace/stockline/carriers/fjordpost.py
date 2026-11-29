"""Carrier integration: Fjordpost. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "fjordpost"
DIVISOR = 6000
FUEL_PCT = Decimal("8.4")
MAX_KG = Decimal("30")
REMOTE_ZONES = ['Z1', 'Z8']
REMOTE_FEE = Decimal("5.85")

# zone -> [(max_kg, price)]
RATES = {
    "Z6": [("2", "9.75"), ("4", "13.76"), ("14", "19.36"), ("24", "21.43"), ("34", "24.34"), ("36", "27.44")],
    "Z5": [("1", "8.20"), ("2", "11.81"), ("12", "17.21"), ("14", "22.16")],
    "Z1": [("5", "9.21"), ("6", "10.12"), ("16", "11.80"), ("21", "16.07")],
    "Z3": [("2", "8.04"), ("3", "10.05"), ("4", "15.98"), ("6", "17.18"), ("16", "20.91"), ("26", "24.82")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.75")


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
    return {'Z5': 4, 'Z7': 4, 'Z3': 1, 'Z8': 4}.get(zone, 4)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
