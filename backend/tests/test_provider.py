
import asyncio

import httpx
import pytest

from app.providers import openai_compatible as provider


class FakeAsyncClient:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False

    async def post(self, url, headers, json):
        if self.error:
            raise self.error
        return self.response


def make_response(status_code=200, data=None):
    return httpx.Response(
        status_code,
        json=data or {},
        request=httpx.Request(
            "POST",
            "https://example.com/v1/chat/completions",
        ),
    )


def configure_provider(monkeypatch, response=None, error=None):
    monkeypatch.setattr(provider.settings, "AI_API_KEY", "test-key")
    monkeypatch.setattr(
        provider.settings,
        "AI_BASE_URL",
        "https://example.com/v1",
    )
    monkeypatch.setattr(provider.settings, "AI_MODEL", "test-model")

    monkeypatch.setattr(
        provider.httpx,
        "AsyncClient",
        lambda timeout: FakeAsyncClient(response=response, error=error),
    )


def test_successful_provider_response(monkeypatch):
    configure_provider(
        monkeypatch,
        response=make_response(
            data={
                "choices": [
                    {"message": {"content": "Hello from SHADOW"}}
                ]
            }
        ),
    )

    result = asyncio.run(
        provider.generate_response(
            [{"role": "user", "content": "Hello"}]
        )
    )

    assert result == "Hello from SHADOW"


def test_missing_api_key_returns_clear_error(monkeypatch):
    monkeypatch.setattr(
        provider.settings,
        "AI_API_KEY",
        "YOUR_API_KEY_HERE",
    )

    with pytest.raises(provider.AIProviderError, match="API key"):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )


def test_http_error_is_handled(monkeypatch):
    configure_provider(
        monkeypatch,
        response=make_response(
            status_code=401,
            data={"error": "Unauthorized"},
        ),
    )

    with pytest.raises(provider.AIProviderError, match="HTTP 401"):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )


def test_unexpected_response_format_is_handled(monkeypatch):
    configure_provider(
        monkeypatch,
        response=make_response(data={"unexpected": "format"}),
    )

    with pytest.raises(
        provider.AIProviderError,
        match="unexpected response",
    ):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )


def test_empty_provider_response_is_rejected(monkeypatch):
    configure_provider(
        monkeypatch,
        response=make_response(
            data={"choices": [{"message": {"content": "   "}}]}
        ),
    )

    with pytest.raises(provider.AIProviderError, match="empty response"):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )


def test_provider_timeout_is_handled(monkeypatch):
    configure_provider(
        monkeypatch,
        error=httpx.TimeoutException("Request timed out"),
    )

    with pytest.raises(provider.AIProviderError, match="timed out"):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )


def test_provider_connection_error_is_handled(monkeypatch):
    request = httpx.Request(
        "POST",
        "https://example.com/v1/chat/completions",
    )

    configure_provider(
        monkeypatch,
        error=httpx.ConnectError(
            "Connection failed",
            request=request,
        ),
    )

    with pytest.raises(provider.AIProviderError, match="Could not connect"):
        asyncio.run(
            provider.generate_response(
                [{"role": "user", "content": "Hello"}]
            )
        )
        
