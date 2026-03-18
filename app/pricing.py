from app.models import QuoteItemRequest, QuoteItemResponse


def calculate_line_total(item: QuoteItemRequest) -> float:
    return round(item.unit_cost * (1 + item.margin_pct / 100) * item.qty, 2)


def calculate_quote(items: list[QuoteItemRequest]) -> tuple[list[QuoteItemResponse], float]:
    line_items: list[QuoteItemResponse] = []
    grand_total = 0.0

    for item in items:
        line_total = calculate_line_total(item)
        grand_total += line_total
        line_items.append(
            QuoteItemResponse(
                description=item.description,
                unit_cost=item.unit_cost,
                margin_pct=item.margin_pct,
                qty=item.qty,
                line_total=line_total,
            )
        )

    return line_items, round(grand_total, 2)
