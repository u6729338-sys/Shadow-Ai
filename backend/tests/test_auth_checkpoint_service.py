
import pytest

from app.auth_models import User
from app.config import settings
from app.database import get_db
from app.services.auth_audit_service import record_auth_event
from app.services.auth_checkpoint_service import (
    create_audit_checkpoint,
    verify_audit_checkpoint,
)


TEST_CHECKPOINT_SECRET = (
    "SHADOW-TEST-CHECKPOINT-SECRET-32-BYTES-MINIMUM"
)


@pytest.fixture
def checkpoint_db(client, monkeypatch):
    monkeypatch.setattr(
        settings,
        "AUDIT_CHECKPOINT_SECRET",
        TEST_CHECKPOINT_SECRET,
    )

    db_factory = client.app.dependency_overrides[get_db]
    db = next(db_factory())

    user = User(
        username="checkpoint_test_user",
        password_hash="test-hash",
        is_owner=True,
        is_active=True,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    record_auth_event(
        db,
        "login_success",
        user.id,
    )
    db.commit()

    try:
        yield db
    finally:
        db.close()


def test_checkpoint_can_be_created(checkpoint_db):
    result = create_audit_checkpoint(checkpoint_db)

    assert result["algorithm"] == "HMAC-SHA256"
    assert len(result["signature"]) == 64
    assert result["checkpoint"]["event_count"] == 1


def test_valid_checkpoint_can_be_verified(checkpoint_db):
    checkpoint = create_audit_checkpoint(checkpoint_db)

    result = verify_audit_checkpoint(
        checkpoint_db,
        checkpoint,
    )

    assert result["valid"] is True


def test_modified_signature_is_rejected(checkpoint_db):
    checkpoint = create_audit_checkpoint(checkpoint_db)
    checkpoint["signature"] = "0" * 64

    result = verify_audit_checkpoint(
        checkpoint_db,
        checkpoint,
    )

    assert result["valid"] is False


def test_checkpoint_detects_new_events(checkpoint_db):
    checkpoint = create_audit_checkpoint(checkpoint_db)

    record_auth_event(
        checkpoint_db,
        "logout",
        user_id=1,
    )
    checkpoint_db.commit()

    result = verify_audit_checkpoint(
        checkpoint_db,
        checkpoint,
    )

    assert result["valid"] is False


def test_checkpoint_requires_strong_secret(
    checkpoint_db,
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "AUDIT_CHECKPOINT_SECRET",
        "short",
    )

    with pytest.raises(RuntimeError):
        create_audit_checkpoint(checkpoint_db)
