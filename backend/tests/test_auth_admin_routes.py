
import pytest

from app.auth_models import AuthEvent, User
from app.config import settings
from app.database import get_db
from app.services.auth_service import create_access_token


@pytest.fixture
def audit_users(client, monkeypatch):
    # Test-only secret. Never use this value in production.
    monkeypatch.setattr(
        settings,
        "AUTH_SECRET_KEY",
        "SHADOW-TEST-ONLY-SECRET-KEY-32-BYTES-MINIMUM",
    )

    db_factory = client.app.dependency_overrides[get_db]
    db = next(db_factory())

    try:
        owner = User(
            username="audit_owner_test",
            password_hash="test-hash",
            is_owner=True,
            is_active=True,
        )

        ordinary_user = User(
            username="audit_regular_test",
            password_hash="test-hash",
            is_owner=False,
            is_active=True,
        )

        db.add_all([owner, ordinary_user])
        db.commit()

        db.refresh(owner)
        db.refresh(ordinary_user)

        owner_token = create_access_token(owner.id)
        user_token = create_access_token(ordinary_user.id)

        db.add_all([
            AuthEvent(
                user_id=owner.id,
                event_type="login_success",
            ),
            AuthEvent(
                user_id=ordinary_user.id,
                event_type="login_failure",
            ),
        ])

        db.commit()

        return owner_token, user_token

    finally:
        db.close()


def test_owner_can_view_auth_events(client, audit_users):
    owner_token, _ = audit_users

    response = client.get(
        "/api/v1/admin/auth/events",
        headers={
            "Authorization": f"Bearer {owner_token}"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_ordinary_user_cannot_view_auth_events(
    client,
    audit_users,
):
    _, user_token = audit_users

    response = client.get(
        "/api/v1/admin/auth/events",
        headers={
            "Authorization": f"Bearer {user_token}"
        },
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_view_auth_events(client):
    response = client.get(
        "/api/v1/admin/auth/events"
    )

    assert response.status_code == 401


def test_event_filter_works(client, audit_users):
    owner_token, _ = audit_users

    response = client.get(
        "/api/v1/admin/auth/events",
        params={"event_type": "login_success"},
        headers={
            "Authorization": f"Bearer {owner_token}"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["event_type"] == "login_success"


def test_invalid_pagination_is_rejected(client, audit_users):
    owner_token, _ = audit_users

    response = client.get(
        "/api/v1/admin/auth/events",
        params={"limit": 101},
        headers={
            "Authorization": f"Bearer {owner_token}"
        },
    )

    assert response.status_code == 422
