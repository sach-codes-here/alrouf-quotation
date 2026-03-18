import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
def payload():
    return {
        "customer_name": "Acme Corp",
        "items": [
            {"description": "Widget A", "unit_cost": 10.0, "margin_pct": 20.0, "qty": 5},
            {"description": "Widget B", "unit_cost": 25.0, "margin_pct": 15.0, "qty": 3},
        ],
        "delivery_terms": "FOB Destination, Net 30",
        "notes": "Fragile items",
        "language": "english",
    }


@pytest.mark.anyio
async def test_quote_returns_200(payload):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/quote", json=payload)
    assert resp.status_code == 200


@pytest.mark.anyio
async def test_quote_line_totals(payload):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/quote", json=payload)
    data = resp.json()
    assert data["line_items"][0]["line_total"] == 60.0
    assert data["line_items"][1]["line_total"] == 86.25


@pytest.mark.anyio
async def test_quote_grand_total(payload):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/quote", json=payload)
    data = resp.json()
    assert data["grand_total"] == 146.25


@pytest.mark.anyio
async def test_quote_email_draft_present(payload):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/quote", json=payload)
    data = resp.json()
    assert "email_draft" in data
    assert len(data["email_draft"]) > 0
    assert "Acme Corp" in data["email_draft"]


@pytest.mark.anyio
async def test_quote_arabic_language(payload):
    payload["language"] = "arabic"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/quote", json=payload)
    data = resp.json()
    assert "عرض سعر" in data["email_draft"]


@pytest.mark.anyio
async def test_quote_empty_items_returns_422():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/quote",
            json={
                "customer_name": "Test",
                "items": [],
                "delivery_terms": "Net 30",
            },
        )
    assert resp.status_code == 422


@pytest.mark.anyio
async def test_quote_missing_fields_returns_422():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/quote", json={})
    assert resp.status_code == 422
