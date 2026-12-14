"""Order pricing: line items, discount codes and sales tax.

All money values are Decimal and rounded to cents with ROUND_HALF_UP.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")

DISCOUNT_CODES: dict[str, Decimal] = {
    "WELCOME10": Decimal("0.10"),
    "SPRING15": Decimal("0.15"),
    "VIP25": Decimal("0.25"),
}

TAX_RATES: dict[str, Decimal] = {
    "AB": Decimal("0.05"),
    "BC": Decimal("0.12"),
    "ON": Decimal("0.13"),
}


def to_cents(value: Decimal) -> Decimal:
    """Round a Decimal to whole cents."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class LineItem:
    sku: str
    unit_price: Decimal
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError(f"quantity must be at least 1, got {self.quantity}")
        if self.unit_price < 0:
            raise ValueError(f"unit_price cannot be negative, got {self.unit_price}")

    @property
    def line_total(self) -> Decimal:
        return to_cents(self.unit_price * self.quantity)


def bulk_discount_rate(quantity: int) -> Decimal:
    """Volume discount: 5% off at 10+ units, 10% off at 50+ units."""
    if quantity >= 50:
        return Decimal("0.10")
    if quantity >= 10:
        return Decimal("0.05")
    return Decimal("0")


def subtotal(items: list[LineItem]) -> Decimal:
    """Sum of all line totals, after each line's bulk discount."""
    return to_cents(
        sum(
            (item.line_total * (1 - bulk_discount_rate(item.quantity)) for item in items),
            Decimal("0"),
        )
    )


def apply_discount_code(amount: Decimal, code: str | None) -> Decimal:
    """Apply a discount code to an amount. Codes are case-insensitive."""
    if not code:
        return to_cents(amount)
    rate = DISCOUNT_CODES.get(code.strip().upper())
    if rate is None:
        raise ValueError(f"unknown discount code: {code!r}")
    return to_cents(amount * (1 - rate))


def sales_tax(amount: Decimal, province: str) -> Decimal:
    """Sales tax owed on an amount for a province code."""
    rate = TAX_RATES.get(province.upper())
    if rate is None:
        raise ValueError(f"unsupported province: {province!r}")
    return to_cents(amount * rate)


def order_total(items: list[LineItem], province: str, code: str | None = None) -> Decimal:
    """Subtotal, minus any discount code, plus sales tax on the discounted amount."""
    discounted = apply_discount_code(subtotal(items), code)
    return to_cents(discounted + sales_tax(discounted, province))
