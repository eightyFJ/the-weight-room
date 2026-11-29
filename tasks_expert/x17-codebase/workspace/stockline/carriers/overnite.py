"""Carrier integration: Overnite. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "overnite"
DIVISOR = 6000
FUEL_PCT = Decimal("14.7")
MAX_KG = Decimal("30")
REMOTE_ZONES = ['Z3', 'Z7']
REMOTE_FEE = Decimal("5.90")

# zone -> [(max_kg, price)]
RATES = {
    "Z7": [("10", "5.68"), ("11", "11.61"), ("13", "12.64"), ("15", "18.21"), ("20", "20.04"), ("22", "24.82")],
    "Z4": [("10", "4.95"), ("15", "6.09"), ("20", "8.27"), ("21", "10.12"), ("26", "14.69"), ("27", "19.94"), ("37", "21.09")],
    "Z3": [("5", "8.44"), ("15", "9.58"), ("16", "13.24"), ("26", "15.69"), ("28", "21.67")],
    "Z1": [("2", "9.74"), ("12", "15.43"), ("22", "16.68"), ("23", "21.20"), ("25", "25.44"), ("30", "29.83"), ("32", "35.54")],
    "Z5": [("10", "5.87"), ("12", "9.51"), ("22", "15.34"), ("27", "19.61")],
    "Z8": [("10", "9.16"), ("15", "10.40"), ("17", "14.63"), ("22", "20.00"), ("23", "20.86"), ("24", "23.31")],
    "Z6": [("10", "8.89"), ("12", "11.29"), ("22", "12.74"), ("24", "13.77"), ("25", "16.82"), ("30", "21.69"), ("35", "22.65")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("2.19")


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
    return {'Z8': 4, 'Z5': 4, 'Z4': 1, 'Z1': 2}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "economy"}
