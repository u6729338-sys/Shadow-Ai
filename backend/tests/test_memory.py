
from app.config import settings
from app.auth_models import User
from app.database import get_db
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


def test_memory_routes_require_authentication(client):
    assert client.post(
        "/api/v1/memories/",
        json={"content": "Unauthenticated memory"},
    ).status_code == 401

    assert client.get("/api/v1/memories/").status_code == 401

    assert client.put(
        "/api/v1/memories/1",
        json={"content": "Unauthorized update"},
    ).status_code == 401

    assert client.delete(
        "/api/v1/memories/1"
    ).status_code == 401


def test_create_memory(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    response = client.post(
        "/api/v1/memories/",
        headers=headers,
        json={
            "content": "SHADOW is my personal AI assistant.",
            "category": "project",
        },
    )

    assert response.status_code == 201
    assert response.json()["content"] == (
        "SHADOW is my personal AI assistant."
    )
    assert response.json()["category"] == "project"


def test_list_memories(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    client.post(
        "/api/v1/memories/",
        headers=headers,
        json={
            "content": "Remember my project preferences.",
            "category": "preference",
        },
    )

    response = client.get(
        "/api/v1/memories/",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_edit_memory(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    create_response = client.post(
        "/api/v1/memories/",
        headers=headers,
        json={
            "content": "Original memory",
            "category": "general",
        },
    )

    assert create_response.status_code == 201
    memory_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/memories/{memory_id}",
        headers=headers,
        json={
            "content": "Updated memory",
            "category": "important",
        },
    )

    assert response.status_code == 200
    assert response.json()["content"] == "Updated memory"
    assert response.json()["category"] == "important"


def test_delete_memory(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)

    create_response = client.post(
        "/api/v1/memories/",
        headers=headers,
        json={
            "content": "Memory to delete",
            "category": "general",
        },
    )

    assert create_response.status_code == 201
    memory_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/memories/{memory_id}",
        headers=headers,
    )

    assert response.status_code == 200

    list_response = client.get(
        "/api/v1/memories/",
        headers=headers,
    )

    assert list_response.status_code == 200
    assert list_response.json() == []


def test_users_cannot_access_each_others_memories(
    client,
    monkeypatch,
):
    owner_headers = authenticated_headers(client, monkeypatch)
    second_user_headers = create_second_user_headers(client)

    create_response = client.post(
        "/api/v1/memories/",
        headers=owner_headers,
        json={
            "content": "Private owner memory",
            "category": "important",
        },
    )

    assert create_response.status_code == 201
    memory_id = create_response.json()["id"]

    second_user_list = client.get(
        "/api/v1/memories/",
        headers=second_user_headers,
    )

    assert second_user_list.status_code == 200
    assert second_user_list.json() == []

    second_user_update = client.put(
        f"/api/v1/memories/{memory_id}",
        headers=second_user_headers,
        json={
            "content": "Attempted unauthorized update",
        },
    )

    assert second_user_update.status_code == 404

    second_user_delete = client.delete(
        f"/api/v1/memories/{memory_id}",
        headers=second_user_headers,
    )

    assert second_user_delete.status_code == 404

    owner_list = client.get(
        "/api/v1/memories/",
        headers=owner_headers,
    )

    assert owner_list.status_code == 200
    assert len(owner_list.json()) == 1
    assert owner_list.json()[0]["content"] == "Private owner memory"
