
import asyncio

import httpx
import pytest

from app.providers import openai_compatible as provider


class FakeResponse:
    def __init__(self, data=None, status_code=200):
        self.data = data or {
            "choices": [
                {
                    "message": {
                        "content": "Hello from SHADOW."
                    }
                }
            ]
        }
        self.status_code = status_code
        self.request = httpx.Request(
            "POST",
            "https://example.com/v1/chat/completions",
        )

    def raise_for_status(self):
        if self.status_code >= 400:
            response = httpx.Response(
                self.status_code,
                request=self.request,
            )
            raise httpx.HTTPStatusError(
                "Provider request failed.",
                request=self.request,
                response=response,
            )

    def json(self):
        return self.data


class FakeAsyncClient:
    def __init__(self, response, timeout=None):
        self.response = response
        self.timeout = timeout
        self.request_data = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def post(self, url, headers=None, json=None):
        self.request_data = {
            "url": url,
            "headers": headers,
            "json": json,
        }
        return self.response


def test_provider_returns_assistant_response(monkeypatch):
    fake_response = FakeResponse()
    fake_client = FakeAsyncClient(fake_response)

    monkeypatch.setattr(
        provider.settings,
        "AI_API_KEY",
        "test-api-key",
    )
    monkeypatch.setattr(
        provider.httpx,
        "AsyncClient",
        lambda timeout=None: fake_client,
    )

    result = asyncio.run(
        provider.generate_response(
            [{"role": "user", "content": "Hello"}]
        )
    )

    assert result == "Hello from SHADOW."
    assert fake_client.request_data["json"]["messages"][0]["content"] == "Hello"
    assert fake_client.request_data["headers"]["Authorization"] == "Bearer test-api-key"


def test_provider_rejects_missing_api_key(monkeypatch):
    monkeypatch.setattr(
        provider.settings,
        "AI_API_KEY",
        "YOUR_API_KEY_HERE",
    )

    with pytest.raises(provider.AIProviderError):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )


def test_provider_handles_http_error(monkeypatch):
    fake_response = FakeResponse(status_code=401)
    fake_client = FakeAsyncClient(fake_response)

    monkeypatch.setattr(
        provider.settings,
        "AI_API_KEY",
        "test-api-key",
    )
    monkeypatch.setattr(
        provider.httpx,
        "AsyncClient",
        lambda timeout=None: fake_client,
    )

    with pytest.raises(
        provider.AIProviderError,
        match="HTTP 401",
    ):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )
