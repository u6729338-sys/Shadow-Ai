
import asyncio

import pytest

from app.services import model_pricing_service
from app.services.model_service import ModelServiceError
from app.services.model_pricing_service import (
    ModelPricingError,
    get_verified_model,
)


def test_exact_model_match_returns_pricing(monkeypatch):
    async def fake_get_available_models(search, limit):
        return [
            {
                "id": "provider/model-a",
                "prompt_price": "0",
                "completion_price": "0",
            },
            {
                "id": "provider/model-b",
                "prompt_price": "0.001",
                "completion_price": "0.002",
            },
        ]

    monkeypatch.setattr(
        model_pricing_service,
        "get_available_models",
        fake_get_available_models,
    )

    result = asyncio.run(
        get_verified_model("provider/model-b")
    )

    assert result == {
        "id": "provider/model-b",
        "pricing": {
            "prompt": "0.001",
            "completion": "0.002",
        },
    }


def test_partial_model_match_is_rejected(monkeypatch):
    async def fake_get_available_models(search, limit):
        return [
            {
                "id": "provider/model-other",
                "prompt_price": "0",
                "completion_price": "0",
            }
        ]

    monkeypatch.setattr(
        model_pricing_service,
        "get_available_models",
        fake_get_available_models,
    )

    with pytest.raises(ModelPricingError, match="was not found"):
        asyncio.run(
            get_verified_model("provider/model")
        )


def test_catalogue_failure_is_reported(monkeypatch):
    async def fake_get_available_models(search, limit):
        raise ModelServiceError("Catalogue unavailable")

    monkeypatch.setattr(
        model_pricing_service,
        "get_available_models",
        fake_get_available_models,
    )

    with pytest.raises(
        ModelPricingError,
        match="catalogue is unavailable",
    ):
        asyncio.run(
            get_verified_model("provider/model")
        )


def test_empty_model_id_is_rejected():
    with pytest.raises(ModelPricingError, match="valid model ID"):
        asyncio.run(get_verified_model("   "))
