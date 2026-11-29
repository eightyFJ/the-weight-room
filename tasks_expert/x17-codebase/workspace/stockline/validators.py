"""Input validation for orders coming from the API."""
import re

SKU_RE = re.compile(r"^[A-Z]{3}-\d{4}$")


class ValidationError(ValueError):
    pass


def validate_line(sku: str, qty) -> None:
    if not SKU_RE.match(sku or ""):
        raise ValidationError(f"bad sku {sku!r}")
    if not isinstance(qty, int) or qty <= 0 or qty > 100000:
        raise ValidationError(f"bad qty {qty!r}")


def validate_order(order) -> list:
    problems = []
    if order.due < order.created:
        problems.append("due before created")
    if not order.lines:
        problems.append("no lines")
    for l in order.lines:
        try:
            validate_line(l.sku, l.qty)
        except ValidationError as e:
            problems.append(str(e))
    return problems
