
from app.config import settings


def authenticated_headers(client, monkeypatch):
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

    response = client.post(
        "/api/v1/auth/setup-owner",
        headers={
            "X-SHADOW-Owner-Key": "test-owner-setup-key-123456",
        },
        json={
            "username": "shadowowner",
            "password": "a-strong-test-password-123",
        },
    )

    assert response.status_code == 201

    return {
        "Authorization": (
            f"Bearer {response.json()['access_token']}"
        )
    }


def test_get_empty_conversation_messages(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    create_response = client.post(
        "/api/v1/conversations",
        headers=headers,
        json={"title": "Message Test"},
    )

    assert create_response.status_code == 201
    conversation_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_messages_for_missing_conversation(
    client,
    monkeypatch,
):
    headers = authenticated_headers(client, monkeypatch)

    response = client.get(
        "/api/v1/conversations/999999/messages",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found."
