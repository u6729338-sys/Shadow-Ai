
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


def allow_free_model(monkeypatch):
    async def fake_get_verified_model(requested_id):
        return {
            "id": requested_id,
            "pricing": {
                "prompt": "0",
                "completion": "0",
            },
        }

    monkeypatch.setattr(
        model_pricing_service,
        "get_verified_model",
        fake_get_verified_model,
    )


def test_selected_model_reaches_provider(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)
    captured = {}

    allow_free_model(monkeypatch)

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        captured["model_id"] = model_id

        return {
            "content": "Response from selected model.",
            "provider": "openrouter",
            "model_id": model_id,
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15,
        }

    monkeypatch.setattr(
        chat_service,
        "generate_response_with_usage",
        fake_generate_response_with_usage,
    )

    response = client.post(
        "/api/v1/chat",
        headers=headers,
        json={
            "content": "Hello SHADOW",
            "model_id": "openai/gpt-4o-mini",
        },
    )

    assert response.status_code == 200
    assert captured["model_id"] == "openai/gpt-4o-mini"
    assert response.json()["assistant_message"]["content"] == (
        "Response from selected model."
    )


def test_default_model_used_when_not_selected(
    client,
    monkeypatch,
):
    headers = authenticated_headers(client, monkeypatch)
    captured = {}

    allow_free_model(monkeypatch)

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        captured["model_id"] = model_id

        return {
            "content": "Response from default model.",
            "provider": "openrouter",
            "model_id": settings.AI_MODEL,
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15,
        }

    monkeypatch.setattr(
        chat_service,
        "generate_response_with_usage",
        fake_generate_response_with_usage,
    )

    response = client.post(
        "/api/v1/chat",
        headers=headers,
        json={
            "content": "Hello again",
        },
    )

    assert response.status_code == 200
    assert captured["model_id"] is None


def test_selected_model_keeps_conversation_history(
    client,
    monkeypatch,
):
    headers = authenticated_headers(client, monkeypatch)

    allow_free_model(monkeypatch)

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        return {
            "content": "Model selection works.",
            "provider": "openrouter",
            "model_id": model_id,
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15,
        }

    monkeypatch.setattr(
        chat_service,
        "generate_response_with_usage",
        fake_generate_response_with_usage,
    )

    response = client.post(
        "/api/v1/chat",
        headers=headers,
        json={
            "content": "Test conversation",
            "model_id": "openai/gpt-4o-mini",
        },
    )

    assert response.status_code == 200

    conversation_id = response.json()["conversation_id"]

    history = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=headers,
    )

    assert history.status_code == 200
    assert len(history.json()) == 2
    assert history.json()[0]["role"] == "user"
    assert history.json()[1]["role"] == "assistant"
