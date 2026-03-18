from openai import OpenAI

from app.config import settings
from app.models import Language, QuoteItemResponse


def _build_items_table(line_items: list[QuoteItemResponse]) -> str:
    rows = []
    for item in line_items:
        rows.append(
            f"- {item.description}: {item.qty} x {item.unit_cost:.2f} "
            f"(+{item.margin_pct:.0f}% margin) = {item.line_total:.2f}"
        )
    return "\n".join(rows)


def _build_prompt(
    customer_name: str,
    line_items: list[QuoteItemResponse],
    grand_total: float,
    delivery_terms: str,
    notes: str,
    language: Language,
) -> str:
    items_table = _build_items_table(line_items)
    lang_label = "Arabic" if language == Language.arabic else "English"

    return (
        f"Write a professional quotation email in {lang_label} for customer "
        f'"{customer_name}".\n\n'
        "Return the email draft in Markdown format.\n\n"
        f"Itemized pricing:\n{items_table}\n\n"
        f"Grand total: {grand_total:.2f}\n"
        f"Delivery terms: {delivery_terms}\n"
        f"Notes: {notes}\n\n"
        "The email should be polite, concise, and ready to send. "
        "Include a subject line at the top."
    )


def _generate_mock_email(
    customer_name: str,
    line_items: list[QuoteItemResponse],
    grand_total: float,
    delivery_terms: str,
    notes: str,
    language: Language,
) -> str:
    items_table = _build_items_table(line_items)

    if language == Language.arabic:
        return (
            f"**الموضوع:** عرض سعر لـ {customer_name}\n\n"
            f"عزيزي {customer_name},\n\n"
            f"يسعدنا أن نقدم لكم عرض الأسعار التالي:\n\n"
            f"{items_table}\n\n"
            f"**الإجمالي الكلي:** {grand_total:.2f}\n"
            f"**شروط التسليم:** {delivery_terms}\n"
            f"**ملاحظات:** {notes}\n\n"
            f"مع أطيب التحيات"
        )

    return (
        f"**Subject:** Quotation for {customer_name}\n\n"
        f"Dear {customer_name},\n\n"
        f"Please find below our quotation:\n\n"
        f"{items_table}\n\n"
        f"**Grand Total:** {grand_total:.2f}\n"
        f"**Delivery Terms:** {delivery_terms}\n"
        f"**Notes:** {notes}\n\n"
        f"Best regards"
    )


async def generate_email(
    customer_name: str,
    line_items: list[QuoteItemResponse],
    grand_total: float,
    delivery_terms: str,
    notes: str,
    language: Language,
) -> str:
    if settings.use_mock:
        return _generate_mock_email(
            customer_name, line_items, grand_total, delivery_terms, notes, language
        )

    client = OpenAI(api_key=settings.openai_api_key)
    prompt = _build_prompt(
        customer_name, line_items, grand_total, delivery_terms, notes, language
    )

    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You are a professional business email writer."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=1024,
    )

    return response.choices[0].message.content or ""
