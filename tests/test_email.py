from unittest.mock import MagicMock, patch

import pytest

from app.email_generator import generate_email, _generate_mock_email, _build_prompt
from app.models import Language, QuoteItemResponse


@pytest.fixture
def sample_line_items():
    return [
        QuoteItemResponse(
            description="Widget A", unit_cost=10.0, margin_pct=20.0, qty=5, line_total=60.0
        ),
        QuoteItemResponse(
            description="Widget B", unit_cost=25.0, margin_pct=15.0, qty=3, line_total=86.25
        ),
    ]


def test_mock_email_english(sample_line_items):
    email = _generate_mock_email(
        customer_name="Acme Corp",
        line_items=sample_line_items,
        grand_total=146.25,
        delivery_terms="Net 30",
        notes="Rush order",
        language=Language.english,
    )
    assert "Acme Corp" in email
    assert "146.25" in email
    assert "Net 30" in email
    assert "Subject:" in email


def test_mock_email_arabic(sample_line_items):
    email = _generate_mock_email(
        customer_name="Acme Corp",
        line_items=sample_line_items,
        grand_total=146.25,
        delivery_terms="Net 30",
        notes="Rush order",
        language=Language.arabic,
    )
    assert "Acme Corp" in email
    assert "146.25" in email
    assert "عرض سعر" in email


def test_build_prompt_contains_key_info(sample_line_items):
    prompt = _build_prompt(
        customer_name="Acme Corp",
        line_items=sample_line_items,
        grand_total=146.25,
        delivery_terms="Net 30",
        notes="Handle with care",
        language=Language.english,
    )
    assert "Acme Corp" in prompt
    assert "English" in prompt
    assert "146.25" in prompt
    assert "Widget A" in prompt


def test_build_prompt_arabic_language(sample_line_items):
    prompt = _build_prompt(
        customer_name="Test",
        line_items=sample_line_items,
        grand_total=100.0,
        delivery_terms="FOB",
        notes="",
        language=Language.arabic,
    )
    assert "Arabic" in prompt


@pytest.mark.anyio
async def test_generate_email_mock_mode(sample_line_items):
    with patch("app.email_generator.settings") as mock_settings:
        mock_settings.use_mock = True
        email = await generate_email(
            customer_name="Acme Corp",
            line_items=sample_line_items,
            grand_total=146.25,
            delivery_terms="Net 30",
            notes="",
            language=Language.english,
        )
    assert "Acme Corp" in email


@pytest.mark.anyio
async def test_generate_email_openai_mode(sample_line_items):
    mock_message = MagicMock()
    mock_message.content = "Dear Customer, here is your quote."
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    mock_client_instance = MagicMock()
    mock_client_instance.chat.completions.create.return_value = mock_response

    with (
        patch("app.email_generator.settings") as mock_settings,
        patch("app.email_generator.OpenAI", return_value=mock_client_instance),
    ):
        mock_settings.use_mock = False
        mock_settings.openai_api_key = "sk-test"
        mock_settings.openai_model = "gpt-4o-mini"

        email = await generate_email(
            customer_name="Acme Corp",
            line_items=sample_line_items,
            grand_total=146.25,
            delivery_terms="Net 30",
            notes="",
            language=Language.english,
        )

    assert email == "Dear Customer, here is your quote."
    mock_client_instance.chat.completions.create.assert_called_once()
