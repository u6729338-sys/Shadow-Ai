import pytest

from app.auth_models import User
from app.database import get_db
from app.services.refresh_session_service import (
    RefreshSessionError,
    RefreshTokenReuseDetected,
    create_refresh_session,
    get_valid_refresh_session,
    rotate_refresh_session,
)


@pytest.fixture
def db_session(client):
    override = client.app.dependency_overrides[get_db]
    generator = override()
    db = next(generator)

    try:
        yield db
    finally:
        try:
            next(generator)
        except StopIteration:
            pass


def create_test_user(db):
    user = User(
        username="rotation_test_user",
        password_hash="test-hash",
        is_owner=False,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_refresh_rotation_creates_new_token(db_session):
    user = create_test_user(db_session)

    original_token, _ = create_refresh_session(
        db_session,
        user,
    )
    db_session.commit()

    new_token, new_session = rotate_refresh_session(
        db_session,
        original_token,
    )
    db_session.commit()

    assert new_token != original_token
    assert new_session.user_id == user.id

    with pytest.raises(RefreshSessionError):
        get_valid_refresh_session(
            db_session,
            original_token,
        )

    assert get_valid_refresh_session(
        db_session,
        new_token,
    ).user_id == user.id


def test_reusing_rotated_token_revokes_remaining_sessions(db_session):
    user = create_test_user(db_session)

    original_token, _ = create_refresh_session(
        db_session,
        user,
    )
    db_session.commit()

    replacement_token, _ = rotate_refresh_session(
        db_session,
        original_token,
    )
    db_session.commit()

    with pytest.raises(RefreshTokenReuseDetected):
        rotate_refresh_session(
            db_session,
            original_token,
        )

    db_session.commit()

    with pytest.raises(RefreshSessionError):
        get_valid_refresh_session(
            db_session,
            replacement_token,
        )


def test_unknown_refresh_token_is_rejected(db_session):
    with pytest.raises(RefreshSessionError):
        rotate_refresh_session(
            db_session,
            "unknown-refresh-token-value",
        )


def test_inactive_user_cannot_refresh(db_session):
    user = create_test_user(db_session)

    token, _ = create_refresh_session(
        db_session,
        user,
    )
    db_session.commit()

    user.is_active = False
    db_session.commit()

    with pytest.raises(RefreshSessionError):
        rotate_refresh_session(
            db_session,
            token,
        )
