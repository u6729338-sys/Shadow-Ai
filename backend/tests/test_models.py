from fastapi.testclient import TestClient

from app.main import app
from app.services import model_service


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeAsyncClient:
    def __init__(self, response=None, error=None, **kwargs):
        self.response = response
        self.error = error
        self.params = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def get(self, url, headers=None, params=None):
        self.params = params

        if self.error:
            raise self.error

        return self.response


def test_list_models(monkeypatch):
    payload = {
        "data": [
            {
                "id": "provider/model-one",
                "name": "Model One",
                "context_length": 32000,
                "architecture": {
                    "input_modalities": ["text"],
                    "output_modalities": ["text"],
                },
                "pricing": {
                    "prompt": "0",
                    "completion": "0",
                },
                "supported_parameters": ["temperature"],
            }
        ]
    }

    monkeypatch.setattr(
        model_service.httpx,
        "AsyncClient",
        lambda **kwargs: FakeAsyncClient(
            response=FakeResponse(payload)
        ),
    )

    client = TestClient(app)
    response = client.get("/api/v1/models/")

    assert response.status_code == 200

    result = response.json()

    assert result["count"] == 1
    assert result["models"][0]["id"] == "provider/model-one"
    assert result["models"][0]["name"] == "Model One"


def test_model_search_parameter(monkeypatch):
    payload = {"data": []}
    fake_client = FakeAsyncClient(
        response=FakeResponse(payload)
    )

    monkeypatch.setattr(
        model_service.httpx,
        "AsyncClient",
        lambda **kwargs: fake_client,
    )

    client = TestClient(app)
    response = client.get(
        "/api/v1/models/?search=llama&limit=10"
    )

    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert fake_client.params["q"] == "llama"
    assert fake_client.params["limit"] == 10


def test_invalid_model_limit():
    client = TestClient(app)

    response = client.get("/api/v1/models/?limit=200")

    assert response.status_code == 422


def test_model_provider_timeout(monkeypatch):
    monkeypatch.setattr(
        model_service.httpx,
        "AsyncClient",
        lambda **kwargs: FakeAsyncClient(
            error=model_service.httpx.TimeoutException(
                "Connection timed out"
            )
        ),
    )

    client = TestClient(app)
    response = client.get("/api/v1/models/")

    assert response.status_code == 502
    assert "timed out" in response.json()["detail"].lower()
