
import pytest
from sqlalchemy import text

from app.auth_models import User
from app.config import settings
from app.database import get_db
from app.services.auth_audit_service import record_auth_event
from app.services.auth_service import create_access_token


@pytest.fixture
def integrity_owner(client, monkeypatch):
    monkeypatch.setattr(
        settings,
        "AUTH_SECRET_KEY",
        "SHADOW-TEST-ONLY-SECRET-KEY-32-BYTES-MINIMUM",
    )

    db_factory = client.app.dependency_overrides[get_db]
    db = next(db_factory())

    try:
        owner = User(
            username="integrity_route_owner",
            password_hash="test-hash",
            is_owner=True,
            is_active=True,
        )

        db.add(owner)
        db.commit()
        db.refresh(owner)

        token = create_access_token(owner.id)

        record_auth_event(
            db,
            "login_success",
            owner.id,
        )
        db.commit()

        return {
            "token": token,
            "event_id": (
                db.query(
                    __import__(
                        "app.auth_models",
                        fromlist=["AuthEvent"],
                    ).AuthEvent.id
                )
                .order_by(
                    __import__(
                        "app.auth_models",
                        fromlist=["AuthEvent"],
                    ).AuthEvent.id.desc()
                )
                .first()[0]
            ),
        }

    finally:
        db.close()


def test_owner_can_check_auth_event_integrity(
    client,
    integrity_owner,
):
    response = client.get(
        "/api/v1/admin/auth/integrity",
        headers={
            "Authorization": (
                f"Bearer {integrity_owner['token']}"
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["valid"] is True
    assert response.json()["checked_events"] >= 1


def test_unauthenticated_user_cannot_check_integrity(client):
    response = client.get(
        "/api/v1/admin/auth/integrity"
    )

    assert response.status_code == 401


def test_ordinary_user_cannot_check_integrity(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "AUTH_SECRET_KEY",
        "SHADOW-TEST-ONLY-SECRET-KEY-32-BYTES-MINIMUM",
    )

    db_factory = client.app.dependency_overrides[get_db]
    db = next(db_factory())

    try:
        user = User(
            username="integrity_regular_user",
            password_hash="test-hash",
            is_owner=False,
            is_active=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(user.id)

    finally:
        db.close()

    response = client.get(
        "/api/v1/admin/auth/integrity",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 403


def test_tampered_event_is_reported(
    client,
    integrity_owner,
):
    db_factory = client.app.dependency_overrides[get_db]
    db = next(db_factory())

    try:
        db.execute(
            text(
                """
                UPDATE auth_events
                SET event_type = 'logout'
                WHERE id = :event_id
                """
            ),
            {
                "event_id": integrity_owner["event_id"],
            },
        )
        db.commit()

    finally:
        db.close()

    response = client.get(
        "/api/v1/admin/auth/integrity",
        headers={
            "Authorization": (
                f"Bearer {integrity_owner['token']}"
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert (
        response.json()["failed_event_id"]
        == integrity_owner["event_id"]
    )
