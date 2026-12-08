
from app.config import settings
from app.services import chat_service, model_pricing_service


def allow_free_model(monkeypatch, model_id):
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
    captured = {}

    allow_free_model(monkeypatch, "openai/gpt-4o-mini")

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


def test_default_model_used_when_not_selected(client, monkeypatch):
    captured = {}

    allow_free_model(monkeypatch, settings.AI_MODEL)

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
        json={
            "content": "Hello again",
        },
    )

    assert response.status_code == 200
    assert captured["model_id"] is None


def test_selected_model_keeps_conversation_history(client, monkeypatch):
    allow_free_model(monkeypatch, "openai/gpt-4o-mini")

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
        json={
            "content": "Test conversation",
            "model_id": "openai/gpt-4o-mini",
        },
    )

    assert response.status_code == 200

    conversation_id = response.json()["conversation_id"]

    history = client.get(
        f"/api/v1/conversations/{conversation_id}/messages"
    )

    assert history.status_code == 200
    assert len(history.json()) == 2
    assert history.json()[0]["role"] == "user"
    assert history.json()[1]["role"] == "assistant"
    
