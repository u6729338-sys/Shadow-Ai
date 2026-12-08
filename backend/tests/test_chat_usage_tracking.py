
from decimal import Decimal

from app.database import get_db
from app.models import UsageRecord
from app.services import chat_service, model_pricing_service


def test_successful_chat_saves_usage_record(client, monkeypatch):
    model_id = "provider/free-model"

    async def fake_get_verified_model(requested_id):
        return {
            "id": requested_id,
            "pricing": {
                "prompt": "0.000001",
                "completion": "0.000002",
            },
        }

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        return {
            "content": "SHADOW usage tracking works.",
            "provider": "openrouter",
            "model_id": model_id,
            "prompt_tokens": 1000,
            "completion_tokens": 500,
            "total_tokens": 1500,
        }

    monkeypatch.setattr(
        model_pricing_service,
        "get_verified_model",
        fake_get_verified_model,
    )

    monkeypatch.setattr(
        chat_service,
        "generate_response_with_usage",
        fake_generate_response_with_usage,
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "content": "Test usage tracking",
            "model_id": model_id,
        },
    )

    assert response.status_code == 200, response.text

    conversation_id = response.json()["conversation_id"]

    db_generator = client.app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        usage = (
            db.query(UsageRecord)
            .filter(
                UsageRecord.conversation_id == conversation_id
            )
            .one()
        )

        assert usage.provider == "openrouter"
        assert usage.model_id == model_id
        assert usage.prompt_tokens == 1000
        assert usage.completion_tokens == 500
        assert usage.total_tokens == 1500
        assert usage.cost_usd == Decimal("0.002000")
        assert usage.cost_status == "verified"

    finally:
        db.close()
        try:
            next(db_generator)
        except StopIteration:
            pass
