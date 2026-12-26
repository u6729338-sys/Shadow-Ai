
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


def test_paid_model_is_blocked_before_provider_call(
    client,
    monkeypatch,
):
    headers = authenticated_headers(client, monkeypatch)
    provider_called = False

    async def fake_get_verified_model(model_id):
        return {
            "id": model_id,
            "pricing": {
                "prompt": "0.001",
                "completion": "0.002",
            },
        }

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        nonlocal provider_called
        provider_called = True
        return {
            "content": "This should not be returned.",
            "provider": "openrouter",
            "model_id": model_id,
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
        headers=headers,
        json={
            "content": "Test paid model",
            "model_id": "provider/paid-model",
        },
    )

    assert response.status_code == 400
    assert "paid" in response.json()["detail"].lower()
    assert provider_called is False


def test_unknown_pricing_is_blocked_before_provider_call(
    client,
    monkeypatch,
):
    headers = authenticated_headers(client, monkeypatch)
    provider_called = False

    async def fake_get_verified_model(model_id):
        return {
            "id": model_id,
            "pricing": {
                "prompt": "0",
                "completion": None,
            },
        }

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        nonlocal provider_called
        provider_called = True
        return {
            "content": "This should not be returned.",
            "provider": "openrouter",
            "model_id": model_id,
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
        headers=headers,
        json={
            "content": "Test unknown pricing",
            "model_id": "provider/unknown-model",
        },
    )

    assert response.status_code == 400
    assert "could not be verified" in response.json()["detail"].lower()
    assert provider_called is False


def test_catalogue_failure_blocks_chat(client, monkeypatch):
    headers = authenticated_headers(client, monkeypatch)
    provider_called = False

    async def fake_get_verified_model(model_id):
        raise model_pricing_service.ModelPricingError(
            "Could not verify model pricing because the model catalogue is unavailable."
        )

    async def fake_generate_response_with_usage(
        messages,
        model_id=None,
    ):
        nonlocal provider_called
        provider_called = True
        return {
            "content": "This should not be returned.",
            "provider": "openrouter",
            "model_id": model_id,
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
        headers=headers,
        json={
            "content": "Test catalogue failure",
            "model_id": "provider/model",
        },
    )

    assert response.status_code == 400
    assert "catalogue is unavailable" in response.json()["detail"].lower()
    assert provider_called is False
