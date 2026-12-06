
from decimal import Decimal

import pytest

from app.models import Conversation, UsageRecord
from app.services.usage_service import (
    calculate_request_cost,
    record_usage,
)


def test_calculates_request_cost():
    cost = calculate_request_cost(
        {
            "prompt_tokens": 1000,
            "completion_tokens": 500,
        },
        {
            "prompt": "0.000001",
            "completion": "0.000002",
        },
    )

    assert cost == Decimal("0.002000")


@pytest.mark.parametrize(
    "usage, pricing",
    [
        (None, {"prompt": "0", "completion": "0"}),
        ({}, {"prompt": "0", "completion": "0"}),
        (
            {"prompt_tokens": 10, "completion_tokens": 5},
            {"prompt": None, "completion": "0"},
        ),
        (
            {"prompt_tokens": 10, "completion_tokens": 5},
            {"prompt": "invalid", "completion": "0"},
        ),
        (
            {"prompt_tokens": -1, "completion_tokens": 5},
            {"prompt": "0", "completion": "0"},
        ),
    ],
)
def test_unavailable_or_invalid_cost_returns_none(usage, pricing):
    assert calculate_request_cost(usage, pricing) is None


def test_zero_pricing_produces_zero_cost():
    cost = calculate_request_cost(
        {
            "prompt_tokens": 100,
            "completion_tokens": 50,
        },
        {
            "prompt": "0",
            "completion": "0",
        },
    )

    assert cost == Decimal("0")


def test_records_verified_usage(client):
    from app.database import get_db

    db_dependency = app_db = None

    # Obtain the test database through the active dependency override.
    override = client.app.dependency_overrides[get_db]
    db_generator = override()
    db = next(db_generator)

    try:
        conversation = Conversation(title="Usage test")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        record = record_usage(
            db=db,
            conversation_id=conversation.id,
            provider_result={
                "provider": "openrouter",
                "model_id": "provider/free-model",
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "total_tokens": 150,
            },
            verified_model={
                "id": "provider/free-model",
                "pricing": {
                    "prompt": "0",
                    "completion": "0",
                },
            },
        )

        db.commit()

        saved = (
            db.query(UsageRecord)
            .filter(UsageRecord.id == record.id)
            .one()
        )

        assert saved.model_id == "provider/free-model"
        assert saved.prompt_tokens == 100
        assert saved.completion_tokens == 50
        assert saved.total_tokens == 150
        assert saved.cost_usd == Decimal("0")
        assert saved.cost_status == "verified"

    finally:
        db.close()
        try:
            next(db_generator)
        except StopIteration:
            pass


def test_model_mismatch_does_not_calculate_cost(client):
    from app.database import get_db

    override = client.app.dependency_overrides[get_db]
    db_generator = override()
    db = next(db_generator)

    try:
        conversation = Conversation(title="Mismatch test")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        record = record_usage(
            db=db,
            conversation_id=conversation.id,
            provider_result={
                "provider": "openrouter",
                "model_id": "provider/other-model",
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "total_tokens": 150,
            },
            verified_model={
                "id": "provider/free-model",
                "pricing": {
                    "prompt": "0",
                    "completion": "0",
                },
            },
        )

        db.commit()

        assert record.cost_usd is None
        assert record.cost_status == "unavailable"

    finally:
        db.close()
        try:
            next(db_generator)
        except StopIteration:
            pass
