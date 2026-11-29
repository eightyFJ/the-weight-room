"""Carrier integration: Swiftlane. Rates per zone and weight band, fuel surcharge, remote-area rules."""
from decimal import Decimal, ROUND_HALF_UP
from ..units import chargeable_kg

NAME = "swiftlane"
DIVISOR = 6000
FUEL_PCT = Decimal("5.4")
MAX_KG = Decimal("40")
REMOTE_ZONES = ['Z5', 'Z6']
REMOTE_FEE = Decimal("7.14")

# zone -> [(max_kg, price)]
RATES = {
    "Z4": [("2", "9.12"), ("7", "13.60"), ("12", "16.29"), ("14", "19.64"), ("16", "24.56"), ("18", "29.79"), ("28", "35.66")],
    "Z1": [("1", "10.96"), ("6", "11.91"), ("7", "15.99"), ("12", "20.09"), ("17", "24.63"), ("22", "29.16")],
    "Z2": [("1", "12.53"), ("6", "15.58"), ("7", "18.37"), ("8", "22.83"), ("9", "28.73"), ("19", "31.20")],
    "Z3": [("5", "14.00"), ("6", "15.61"), ("7", "21.02"), ("12", "25.86"), ("13", "31.77"), ("23", "36.83")],
    "Z8": [("5", "9.08"), ("7", "11.34"), ("9", "15.46"), ("10", "20.59"), ("12", "25.26"), ("13", "26.58"), ("18", "27.79")],
    "Z5": [("2", "9.54"), ("4", "11.41"), ("14", "14.90"), ("19", "17.80"), ("29", "19.58"), ("30", "20.82"), ("35", "23.20")],
    "Z7": [("1", "4.78"), ("6", "8.03"), ("7", "10.86"), ("12", "14.01"), ("13", "16.67"), ("15", "19.03")],
    "Z6": [("5", "8.46"), ("7", "12.93"), ("17", "15.03"), ("22", "20.18"), ("27", "21.69"), ("32", "26.82")],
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
    return Decimal(bands[-1][1]) + extra * Decimal("0.84")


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
    return {'Z2': 1, 'Z6': 4, 'Z5': 6, 'Z4': 6}.get(zone, 2)


def label_fields(order_id: str, zone: str, kg) -> dict:
    return {"carrier": NAME, "ref": f"{NAME[:3].upper()}-{order_id}", "zone": zone, "kg": str(kg),
            "service": "standard"}
