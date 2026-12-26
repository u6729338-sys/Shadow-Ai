
from app.config import settings
from app.services import chat_service, model_pricing_service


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


def test_chat_requires_authentication(client):
    response = client.post(
        "/api/v1/chat",
        json={"content": "Hello SHADOW"},
    )

    assert response.status_code == 401


def test_relevant_memory_is_added_to_ai_context(
    client,
    monkeypatch,
):
    headers = authenticated_headers(client, monkeypatch)

    captured_messages = []
    captured_model_ids = []

    async def fake_get_verified_model(model_id):
        return {
            "id": model_id,
            "pricing": {
                "prompt": "0",
                "completion": "0",
            },
        }

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        captured_messages.extend(messages)
        captured_model_ids.append(model_id)

        return {
            "content": "Memory context received.",
            "provider": "openrouter",
            "model_id": (
                model_id or chat_service.settings.AI_MODEL
            ),
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15,
        }

    monkeypatch.setattr(
        model_pricing_service,
        "get_verified_model",
        fake_get_verified_model,
    )

    monkeypatch.setattr(
        chat_service,
        "generate_response_with_usage",
        fake_generate_response_with_usage,
    )

    memory_response = client.post(
        "/api/v1/memories/",
        headers=headers,
        json={
            "content": "SHADOW is my personal AI assistant project.",
            "category": "project",
        },
    )

    assert memory_response.status_code == 201

    chat_response = client.post(
        "/api/v1/chat",
        headers=headers,
        json={
            "content": "Tell me about my SHADOW project.",
        },
    )

    assert chat_response.status_code == 200

    system_messages = [
        message["content"]
        for message in captured_messages
        if message["role"] == "system"
    ]

    assert any(
        "SHADOW is my personal AI assistant project."
        in message
        for message in system_messages
    )

    assert captured_model_ids == [None]

def test_chat_never_receives_another_users_memories(
    client,
    monkeypatch,
):
    owner_headers = authenticated_headers(client, monkeypatch)

    db_generator = client.app.dependency_overrides[
        __import__("app.database", fromlist=["get_db"]).get_db
    ]()
    db = next(db_generator)

    try:
        from app.auth_models import User
        from app.memory_models import Memory
        from app.services.auth_service import create_access_token

        second_user = User(
            username="privateuser",
            password_hash="unused-test-password-hash",
            is_owner=False,
            is_active=True,
        )

        db.add(second_user)
        db.commit()
        db.refresh(second_user)

        second_user_headers = {
            "Authorization": (
                f"Bearer {create_access_token(second_user.id)}"
            )
        }

        db.add(
            Memory(
                user_id=second_user.id,
                content="Secret project codeword is ORCHID-742.",
                category="important",
                source="user",
            )
        )
        db.commit()

    finally:
        db_generator.close()

    captured_messages = []

    async def fake_get_verified_model(model_id):
        return {
            "id": model_id,
            "pricing": {
                "prompt": "0",
                "completion": "0",
            },
        }

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        captured_messages.extend(messages)

        return {
            "content": "I only received the current user's context.",
            "provider": "openrouter",
            "model_id": model_id or chat_service.settings.AI_MODEL,
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15,
        }

    monkeypatch.setattr(
        model_pricing_service,
        "get_verified_model",
        fake_get_verified_model,
    )
    monkeypatch.setattr(
        chat_service,
        "generate_response_with_usage",
        fake_generate_response_with_usage,
    )

    response = client.post(
        "/api/v1/chat",
        headers=owner_headers,
        json={
            "content": "Tell me about my project.",
        },
    )

    assert response.status_code == 200

    prompt_text = "\n".join(
        message["content"]
        for message in captured_messages
    )

    assert "ORCHID-742" not in prompt_text
    assert "Secret project codeword" not in prompt_text

    second_user_memory_list = client.get(
        "/api/v1/memories/",
        headers=second_user_headers,
    )

    assert second_user_memory_list.status_code == 200
    assert len(second_user_memory_list.json()) == 1
