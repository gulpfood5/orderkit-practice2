from decimal import Decimal

import pytest

from orderkit.pricing import LineItem, bulk_discount_rate, subtotal

D = Decimal


@pytest.mark.parametrize(
    ("quantity", "expected"),
    [(1, D("0")), (9, D("0")), (10, D("0.05")), (49, D("0.05")), (50, D("0.10")), (120, D("0.10"))],
)
def test_bulk_discount_tiers(quantity, expected):
    assert bulk_discount_rate(quantity) == expected


def test_subtotal_applies_bulk_discount_per_line():
    items = [LineItem("PEN", D("2.00"), 10), LineItem("MUG", D("10.00"), 1)]
    # 20.00 - 5% = 19.00, plus 10.00
    assert subtotal(items) == D("29.00")
