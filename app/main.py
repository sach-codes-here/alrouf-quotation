from fastapi import FastAPI

from app.email_generator import generate_email
from app.models import QuoteRequest, QuoteResponse
from app.pricing import calculate_quote

app = FastAPI(
    title="Quotation Microservice",
    description="Calculates quotation line totals, grand totals, and generates bilingual email drafts.",
    version="1.0.0",
)


@app.post("/quote", response_model=QuoteResponse)
async def create_quote(request: QuoteRequest) -> QuoteResponse:
    line_items, grand_total = calculate_quote(request.items)

    email_draft = await generate_email(
        customer_name=request.customer_name,
        line_items=line_items,
        grand_total=grand_total,
        delivery_terms=request.delivery_terms,
        notes=request.notes,
        language=request.language,
    )

    return QuoteResponse(
        line_items=line_items,
        grand_total=grand_total,
        email_draft=email_draft,
    )
