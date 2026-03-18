from enum import Enum

from pydantic import BaseModel, Field


class Language(str, Enum):
    english = "english"
    arabic = "arabic"


class QuoteItemRequest(BaseModel):
    description: str = Field(..., examples=["Widget A"])
    unit_cost: float = Field(..., gt=0, examples=[10.0])
    margin_pct: float = Field(..., ge=0, examples=[20.0])
    qty: int = Field(..., gt=0, examples=[5])


class QuoteRequest(BaseModel):
    customer_name: str = Field(..., examples=["Acme Corp"])
    items: list[QuoteItemRequest] = Field(..., min_length=1)
    delivery_terms: str = Field(..., examples=["FOB Destination, Net 30"])
    notes: str = Field("", examples=["Fragile items"])
    language: Language = Field(Language.english)


class QuoteItemResponse(BaseModel):
    description: str
    unit_cost: float
    margin_pct: float
    qty: int
    line_total: float


class QuoteResponse(BaseModel):
    line_items: list[QuoteItemResponse]
    grand_total: float
    email_draft: str
