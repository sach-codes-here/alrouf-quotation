# Quotation Microservice

A FastAPI microservice that calculates quotation line totals, grand totals, and generates bilingual (English/Arabic) email drafts using OpenAI.

## Quick Start

### Local Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy the environment template and edit as needed:

```bash
cp .env.example .env
```

Run the server (mock mode is enabled by default — no API key required):

```bash
uvicorn app.main:app --reload
```

The API docs are available at http://localhost:8000/docs.

### Docker

```bash
docker build -t quotation .
docker run -p 8000:8000 quotation
```

To use real OpenAI responses:

```bash
docker run -p 8000:8000 -e USE_MOCK=false -e OPENAI_API_KEY=sk-... quotation
```

## API

### POST /quote

**Request:**

```json
{
  "customer_name": "Acme Corp",
  "items": [
    { "description": "Widget A", "unit_cost": 10.0, "margin_pct": 20.0, "qty": 5 },
    { "description": "Widget B", "unit_cost": 25.0, "margin_pct": 15.0, "qty": 3 }
  ],
  "delivery_terms": "FOB Destination, Net 30",
  "notes": "Fragile items",
  "language": "english"
}
```

**Response:**

```json
{
  "line_items": [
    { "description": "Widget A", "unit_cost": 10.0, "margin_pct": 20.0, "qty": 5, "line_total": 60.0 },
    { "description": "Widget B", "unit_cost": 25.0, "margin_pct": 15.0, "qty": 3, "line_total": 86.25 }
  ],
  "grand_total": 146.25,
  "email_draft": "Subject: Quotation for Acme Corp\n\nDear Acme Corp, ..."
}
```

**Pricing formula:** `line_total = unit_cost × (1 + margin_pct / 100) × qty`

**Language options:** `english`, `arabic`

## Configuration

| Variable | Default | Description |
|---|---|---|
| `USE_MOCK` | `true` | Use template-based emails instead of OpenAI |
| `OPENAI_API_KEY` | _(empty)_ | Required when `USE_MOCK=false` |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model to use for email generation |

## Tests

```bash
source .venv/bin/activate
pytest tests/ -v
```
