
import pytest

from app.auth_models import AuthEvent, User
from app.services.auth_audit_service import (
    ALLOWED_AUTH_EVENTS,
    record_auth_event,
)


def test_allowed_auth_events_are_recorded(client):
    db = next(
        client.app.dependency_overrides[
            __import__("app.database", fromlist=["get_db"]).get_db
        ]()
    )

    try:
        user = User(
            username="audit_test_user",
            password_hash="test-hash",
            is_owner=False,
            is_active=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        for event_type in ALLOWED_AUTH_EVENTS:
            record_auth_event(
                db,
                event_type,
                user.id,
            )

        db.commit()

        events = (
            db.query(AuthEvent)
            .filter(AuthEvent.user_id == user.id)
            .all()
        )

        assert len(events) == len(ALLOWED_AUTH_EVENTS)
        assert {event.event_type for event in events} == ALLOWED_AUTH_EVENTS

    finally:
        db.close()


def test_unsupported_auth_event_is_rejected(client):
    db_factory = client.app.dependency_overrides[
        __import__("app.database", fromlist=["get_db"]).get_db
    ]
    db = next(db_factory())

    try:
        with pytest.raises(ValueError):
            record_auth_event(
                db,
                "password_or_token_exposed",
            )
    finally:
        db.close()


def test_auth_event_can_exist_without_user(client):
    db_factory = client.app.dependency_overrides[
        __import__("app.database", fromlist=["get_db"]).get_db
    ]
    db = next(db_factory())

    try:
        event = record_auth_event(
            db,
            "login_failure",
        )

        db.commit()
        db.refresh(event)

        assert event.user_id is None
        assert event.event_type == "login_failure"

    finally:
        db.close()
