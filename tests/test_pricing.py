from app.models import QuoteItemRequest
from app.pricing import calculate_line_total, calculate_quote


def test_basic_line_total():
    item = QuoteItemRequest(description="Widget A", unit_cost=10.0, margin_pct=20.0, qty=5)
    assert calculate_line_total(item) == 60.0


def test_zero_margin():
    item = QuoteItemRequest(description="Widget", unit_cost=50.0, margin_pct=0.0, qty=3)
    assert calculate_line_total(item) == 150.0


def test_fractional_margin():
    item = QuoteItemRequest(description="Widget", unit_cost=25.0, margin_pct=15.0, qty=3)
    assert calculate_line_total(item) == 86.25


def test_single_qty():
    item = QuoteItemRequest(description="Widget", unit_cost=100.0, margin_pct=10.0, qty=1)
    assert calculate_line_total(item) == 110.0


def test_large_values():
    item = QuoteItemRequest(description="Bulk", unit_cost=9999.99, margin_pct=50.0, qty=1000)
    expected = round(9999.99 * 1.5 * 1000, 2)
    assert calculate_line_total(item) == expected


def test_calculate_quote_multiple_items():
    items = [
        QuoteItemRequest(description="A", unit_cost=10.0, margin_pct=20.0, qty=5),
        QuoteItemRequest(description="B", unit_cost=25.0, margin_pct=15.0, qty=3),
    ]
    line_items, grand_total = calculate_quote(items)
    assert len(line_items) == 2
    assert line_items[0].line_total == 60.0
    assert line_items[1].line_total == 86.25
    assert grand_total == 146.25


def test_calculate_quote_preserves_fields():
    items = [QuoteItemRequest(description="Test", unit_cost=10.0, margin_pct=0.0, qty=2)]
    line_items, grand_total = calculate_quote(items)
    assert line_items[0].description == "Test"
    assert line_items[0].unit_cost == 10.0
    assert line_items[0].margin_pct == 0.0
    assert line_items[0].qty == 2
    assert grand_total == 20.0
