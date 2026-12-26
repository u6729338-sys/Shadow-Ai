import pytest

from app.auth_models import User
from app.database import get_db
from app.services.refresh_session_service import (
    RefreshSessionError,
    create_refresh_session,
    get_valid_refresh_session,
    revoke_all_user_sessions,
    revoke_refresh_session,
)


def get_test_db(client):
    override = client.app.dependency_overrides[get_db]
    generator = override()
    return next(generator), generator


@pytest.fixture
def db_session(client):
    db, generator = get_test_db(client)

    try:
        yield db
    finally:
        try:
            next(generator)
        except StopIteration:
            pass


def create_test_user(db):
    user = User(
        username="refresh_test_user",
        password_hash="test-hash",
        is_owner=False,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_create_refresh_session(db_session):
    user = create_test_user(db_session)

    raw_token, session = create_refresh_session(
        db_session,
        user,
    )

    assert raw_token
    assert session.user_id == user.id
    assert session.token_hash != raw_token
    assert len(session.token_hash) == 64


def test_refresh_token_can_be_validated(db_session):
    user = create_test_user(db_session)

    raw_token, _ = create_refresh_session(
        db_session,
        user,
    )
    db_session.commit()

    session = get_valid_refresh_session(
        db_session,
        raw_token,
    )

    assert session.user_id == user.id


def test_invalid_refresh_token_is_rejected(db_session):
    with pytest.raises(RefreshSessionError):
        get_valid_refresh_session(
            db_session,
            "not-a-valid-token",
        )


def test_revoked_refresh_token_is_rejected(db_session):
    user = create_test_user(db_session)

    raw_token, _ = create_refresh_session(
        db_session,
        user,
    )
    db_session.commit()

    assert revoke_refresh_session(
        db_session,
        raw_token,
    ) is True

    db_session.commit()

    with pytest.raises(RefreshSessionError):
        get_valid_refresh_session(
            db_session,
            raw_token,
        )


def test_revoke_all_user_sessions(db_session):
    user = create_test_user(db_session)

    token_one, _ = create_refresh_session(
        db_session,
        user,
    )
    token_two, _ = create_refresh_session(
        db_session,
        user,
    )
    db_session.commit()

    count = revoke_all_user_sessions(
        db_session,
        user.id,
    )
    db_session.commit()

    assert count == 2

    with pytest.raises(RefreshSessionError):
        get_valid_refresh_session(db_session, token_one)

    with pytest.raises(RefreshSessionError):
        get_valid_refresh_session(db_session, token_two)
