from app.services import model_routes


def test_model_catalogue_returns_models(client, monkeypatch):
    async def fake_get_available_models(search=None, limit=50):
        return [
            {
                "id": "openai/gpt-test",
                "name": "GPT Test",
                "context_length": 8192,
                "input_modalities": ["text"],
                "output_modalities": ["text"],
                "prompt_price": "0",
                "completion_price": "0",
                "supported_parameters": ["temperature"],
            }
        ]

    monkeypatch.setattr(
        model_routes,
        "get_available_models",
        fake_get_available_models,
    )

    response = client.get("/api/v1/models/")

    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["models"][0]["id"] == "openai/gpt-test"


def test_model_catalogue_validates_limit(client):
    response = client.get("/api/v1/models/?limit=0")
    assert response.status_code == 422

    response = client.get("/api/v1/models/?limit=101")
    assert response.status_code == 422


def test_model_catalogue_validates_search_length(client):
    response = client.get(
        "/api/v1/models/",
        params={"search": "x" * 101},
    )

    assert response.status_code == 422


def test_model_catalogue_handles_provider_failure(
    client,
    monkeypatch,
):
    async def fake_get_available_models(search=None, limit=50):
        raise model_routes.ModelServiceError(
            "Catalogue unavailable"
        )

    monkeypatch.setattr(
        model_routes,
        "get_available_models",
        fake_get_available_models,
    )

    response = client.get("/api/v1/models/")

    assert response.status_code == 502
    assert response.json()["detail"] == "Catalogue unavailable"
