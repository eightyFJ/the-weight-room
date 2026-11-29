"""Unit conversions for shipping weights and volumes."""
from decimal import Decimal

KG_PER_LB = Decimal("0.45359237")
CM3_PER_IN3 = Decimal("16.387064")


def lb_to_kg(lb) -> Decimal:
    return Decimal(str(lb)) * KG_PER_LB


def kg_to_lb(kg) -> Decimal:
    return Decimal(str(kg)) / KG_PER_LB


def volumetric_kg(l_cm, w_cm, h_cm, divisor: int = 5000) -> Decimal:
    return Decimal(l_cm) * Decimal(w_cm) * Decimal(h_cm) / Decimal(divisor)


def chargeable_kg(actual_kg, l_cm, w_cm, h_cm, divisor: int = 5000) -> Decimal:
    return max(Decimal(str(actual_kg)), volumetric_kg(l_cm, w_cm, h_cm, divisor))
