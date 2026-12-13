
from app.config import settings


def configure_auth(monkeypatch):
    monkeypatch.setattr(
        settings,
        "OWNER_SETUP_KEY",
        "test-owner-setup-key-123456",
    )
    monkeypatch.setattr(
        settings,
        "AUTH_SECRET_KEY",
        "test-auth-secret-key-that-is-at-least-32-bytes-long",
    )
    monkeypatch.setattr(
        settings,
        "AUTH_ACCESS_TOKEN_EXPIRE_MINUTES",
        30,
    )


def test_owner_setup_login_and_authenticated_profile(
    client,
    monkeypatch,
):
    configure_auth(monkeypatch)

    setup_response = client.post(
        "/api/v1/auth/setup-owner",
        headers={
            "X-SHADOW-Owner-Key": "test-owner-setup-key-123456",
        },
        json={
            "username": "shadowowner",
            "password": "a-strong-test-password-123",
        },
    )

    assert setup_response.status_code == 201

    setup_data = setup_response.json()

    assert setup_data["token_type"] == "bearer"
    assert setup_data["user"]["username"] == "shadowowner"
    assert setup_data["user"]["is_owner"] is True
    assert setup_data["access_token"]

    profile_response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": (
                f"Bearer {setup_data['access_token']}"
            ),
        },
    )

    assert profile_response.status_code == 200
    assert profile_response.json()["username"] == "shadowowner"

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "shadowowner",
            "password": "a-strong-test-password-123",
        },
    )

    assert login_response.status_code == 200
    assert login_response.json()["user"]["is_owner"] is True

    second_setup_response = client.post(
        "/api/v1/auth/setup-owner",
        headers={
            "X-SHADOW-Owner-Key": "test-owner-setup-key-123456",
        },
        json={
            "username": "anotherowner",
            "password": "another-strong-test-password-123",
        },
    )

    assert second_setup_response.status_code == 409


def test_owner_setup_rejects_invalid_setup_key(
    client,
    monkeypatch,
):
    configure_auth(monkeypatch)

    response = client.post(
        "/api/v1/auth/setup-owner",
        headers={
            "X-SHADOW-Owner-Key": "incorrect-key",
        },
        json={
            "username": "shadowowner",
            "password": "a-strong-test-password-123",
        },
    )

    assert response.status_code == 403


def test_login_rejects_invalid_password(
    client,
    monkeypatch,
):
    configure_auth(monkeypatch)

    client.post(
        "/api/v1/auth/setup-owner",
        headers={
            "X-SHADOW-Owner-Key": "test-owner-setup-key-123456",
        },
        json={
            "username": "shadowowner",
            "password": "a-strong-test-password-123",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "shadowowner",
            "password": "incorrect-password",
        },
    )

    assert response.status_code == 401


def test_profile_rejects_missing_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
