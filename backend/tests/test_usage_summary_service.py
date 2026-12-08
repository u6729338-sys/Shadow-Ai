
from decimal import Decimal

from app.database import get_db
from app.models import Conversation, UsageRecord
from app.services.usage_summary_service import get_usage_summary


def _get_test_db(client):
    override = client.app.dependency_overrides[get_db]
    db_generator = override()
    db = next(db_generator)
    return db, db_generator


def _close_test_db(db, db_generator):
    db.close()
    try:
        next(db_generator)
    except StopIteration:
        pass


def test_empty_usage_summary(client):
    db, generator = _get_test_db(client)

    try:
        summary = get_usage_summary(db)

        assert summary["total_requests"] == 0
        assert summary["total_prompt_tokens"] == 0
        assert summary["total_completion_tokens"] == 0
        assert summary["total_tokens"] == 0
        assert summary["verified_cost_usd"] == Decimal("0")
        assert summary["verified_cost_records"] == 0
        assert summary["unavailable_cost_records"] == 0

    finally:
        _close_test_db(db, generator)


def test_summarizes_verified_and_unavailable_usage(client):
    db, generator = _get_test_db(client)

    try:
        conversation = Conversation(title="Usage summary test")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        db.add_all([
            UsageRecord(
                conversation_id=conversation.id,
                provider="openrouter",
                model_id="provider/model-a",
                prompt_tokens=100,
                completion_tokens=50,
                total_tokens=150,
                cost_usd=Decimal("0.002"),
                cost_status="verified",
            ),
            UsageRecord(
                conversation_id=conversation.id,
                provider="openrouter",
                model_id="provider/model-b",
                prompt_tokens=200,
                completion_tokens=100,
                total_tokens=300,
                cost_usd=None,
                cost_status="unavailable",
            ),
        ])
        db.commit()

        summary = get_usage_summary(db)

        assert summary["total_requests"] == 2
        assert summary["total_prompt_tokens"] == 300
        assert summary["total_completion_tokens"] == 150
        assert summary["total_tokens"] == 450
        assert summary["known_prompt_token_records"] == 2
        assert summary["known_completion_token_records"] == 2
        assert summary["known_total_token_records"] == 2
        assert summary["verified_cost_usd"] == Decimal("0.002")
        assert summary["verified_cost_records"] == 1
        assert summary["unavailable_cost_records"] == 1

    finally:
        _close_test_db(db, generator)


def test_missing_token_counts_are_not_invented(client):
    db, generator = _get_test_db(client)

    try:
        conversation = Conversation(title="Missing usage test")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        db.add(
            UsageRecord(
                conversation_id=conversation.id,
                provider="openrouter",
                model_id="provider/model-c",
                prompt_tokens=None,
                completion_tokens=None,
                total_tokens=None,
                cost_usd=None,
                cost_status="unavailable",
            )
        )
        db.commit()

        summary = get_usage_summary(db)

        assert summary["total_requests"] == 1
        assert summary["total_prompt_tokens"] == 0
        assert summary["total_completion_tokens"] == 0
        assert summary["total_tokens"] == 0
        assert summary["known_prompt_token_records"] == 0
        assert summary["known_completion_token_records"] == 0
        assert summary["known_total_token_records"] == 0
        assert summary["unavailable_cost_records"] == 1

    finally:
        _close_test_db(db, generator)
