from decimal import Decimal

import pytest

from orderkit import LineItem, apply_discount_code, order_total, sales_tax, subtotal

D = Decimal


@pytest.fixture
def cart() -> list[LineItem]:
    return [
        LineItem("MUG-01", D("12.50"), 2),
        LineItem("TEE-02", D("24.99"), 1),
    ]


def test_line_total_multiplies_price_by_quantity():
    assert LineItem("PEN", D("1.25"), 4).line_total == D("5.00")


def test_line_item_rejects_zero_quantity():
    with pytest.raises(ValueError):
        LineItem("PEN", D("1.25"), 0)


def test_line_item_rejects_negative_price():
    with pytest.raises(ValueError):
        LineItem("PEN", D("-1.00"), 1)


def test_subtotal_sums_line_totals(cart):
    assert subtotal(cart) == D("49.99")


def test_subtotal_of_empty_cart_is_zero():
    assert subtotal([]) == D("0.00")


@pytest.mark.parametrize(
    ("code", "expected"),
    [("WELCOME10", D("90.00")), ("spring15", D("85.00")), (" VIP25 ", D("75.00"))],
)
def test_discount_codes(code, expected):
    assert apply_discount_code(D("100.00"), code) == expected


def test_no_code_leaves_amount_unchanged():
    assert apply_discount_code(D("42.10"), None) == D("42.10")


def test_unknown_code_raises():
    with pytest.raises(ValueError):
        apply_discount_code(D("10.00"), "FREESTUFF")


@pytest.mark.parametrize(("province", "expected"), [("AB", D("5.00")), ("bc", D("12.00"))])
def test_sales_tax(province, expected):
    assert sales_tax(D("100.00"), province) == expected


def test_unsupported_province_raises():
    with pytest.raises(ValueError):
        sales_tax(D("100.00"), "ZZ")


def test_order_total_taxes_the_discounted_amount(cart):
    # 49.99 - 10% = 44.99; + 5% AB tax (2.25) = 47.24
    assert order_total(cart, "AB", "WELCOME10") == D("47.24")
