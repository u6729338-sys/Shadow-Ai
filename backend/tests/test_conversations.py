
from app.config import settings
from app.auth_models import User
from app.auth_dependencies import get_db
from app.services.auth_service import create_access_token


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


def create_second_user_headers(client):
    db_generator = client.app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        second_user = User(
            username="seconduser",
            password_hash="unused-test-password-hash",
            is_owner=False,
            is_active=True,
        )

        db.add(second_user)
        db.commit()
        db.refresh(second_user)

        token = create_access_token(second_user.id)

        return {
            "Authorization": f"Bearer {token}",
        }

    finally:
        db_generator.close()


def test_conversations_require_authentication(client):
    response = client.get("/api/v1/conversations")

    assert response.status_code == 401


def test_create_conversation(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    response = client.post(
        "/api/v1/conversations",
        headers=headers,
        json={"title": "SHADOW Test"},
    )

    assert response.status_code == 201
    assert response.json()["title"] == "SHADOW Test"
    assert "id" in response.json()


def test_list_conversations(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    client.post(
        "/api/v1/conversations",
        headers=headers,
        json={"title": "First Conversation"},
    )

    response = client.get(
        "/api/v1/conversations",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_delete_conversation(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    create_response = client.post(
        "/api/v1/conversations",
        headers=headers,
        json={"title": "Delete Me"},
    )

    assert create_response.status_code == 201

    conversation_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/conversations/{conversation_id}",
        headers=headers,
    )

    assert delete_response.status_code == 200

    get_response = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_users_cannot_access_each_others_conversations(
    client,
    monkeypatch,
):
    owner_headers = authenticated_headers(client, monkeypatch)
    second_user_headers = create_second_user_headers(client)

    create_response = client.post(
        "/api/v1/conversations",
        headers=owner_headers,
        json={"title": "Private Owner Conversation"},
    )

    assert create_response.status_code == 201
    conversation_id = create_response.json()["id"]

    second_user_list = client.get(
        "/api/v1/conversations",
        headers=second_user_headers,
    )

    assert second_user_list.status_code == 200
    assert second_user_list.json() == []

    second_user_messages = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=second_user_headers,
    )

    assert second_user_messages.status_code == 404

    second_user_delete = client.delete(
        f"/api/v1/conversations/{conversation_id}",
        headers=second_user_headers,
    )

    assert second_user_delete.status_code == 404

    owner_check = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=owner_headers,
    )

    assert owner_check.status_code == 200
