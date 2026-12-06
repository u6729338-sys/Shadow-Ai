import httpx

from app.config import settings


class ModelServiceError(Exception):
    """Raised when the model catalogue cannot be retrieved."""


def _safe_dict(value) -> dict:
    """Return a dictionary or an empty fallback."""
    return value if isinstance(value, dict) else {}


def _safe_list(value) -> list:
    """Return a list or an empty fallback."""
    return value if isinstance(value, list) else []


async def get_available_models(
    search: str | None = None,
    limit: int = 50,
) -> list[dict]:
    if limit < 1 or limit > 100:
        raise ModelServiceError(
            "Limit must be between 1 and 100."
        )

    url = f"{settings.AI_BASE_URL}/models"

    params = {
        "output_modalities": "text",
        "limit": limit,
        "sort": "pricing-low-to-high",
    }

    if search and search.strip():
        params["q"] = search.strip()

    headers = {
        "Accept": "application/json",
    }

    if settings.AI_API_KEY:
        headers["Authorization"] = (
            f"Bearer {settings.AI_API_KEY}"
        )

    try:
        async with httpx.AsyncClient(
            timeout=settings.AI_TIMEOUT
        ) as client:
            response = await client.get(
                url,
                headers=headers,
                params=params,
            )

        response.raise_for_status()
        payload = response.json()

        if not isinstance(payload, dict):
            raise ModelServiceError(
                "OpenRouter returned an unexpected catalogue format."
            )

        raw_models = payload.get("data")

        if not isinstance(raw_models, list):
            raise ModelServiceError(
                "OpenRouter catalogue does not contain a model list."
            )

        models = []

        for item in raw_models:
            if not isinstance(item, dict):
                continue

            model_id = item.get("id")
            name = item.get("name")

            if not isinstance(model_id, str):
                continue

            if not isinstance(name, str):
                continue

            architecture = _safe_dict(
                item.get("architecture")
            )

            pricing = _safe_dict(
                item.get("pricing")
            )

            models.append(
                {
                    "id": model_id,
                    "name": name,
                    "context_length": item.get(
                        "context_length"
                    ),
                    "input_modalities": _safe_list(
                        architecture.get("input_modalities")
                    ),
                    "output_modalities": _safe_list(
                        architecture.get("output_modalities")
                    ),
                    "prompt_price": pricing.get("prompt"),
                    "completion_price": pricing.get("completion"),
                    "supported_parameters": _safe_list(
                        item.get("supported_parameters")
                    ),
                }
            )

        return models

    except httpx.TimeoutException as exc:
        raise ModelServiceError(
            "The OpenRouter model catalogue request timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise ModelServiceError(
            f"OpenRouter returned HTTP {exc.response.status_code}."
        ) from exc

    except httpx.RequestError as exc:
        raise ModelServiceError(
            "Could not connect to the OpenRouter model catalogue."
        ) from exc

    except (ValueError, TypeError) as exc:
        raise ModelServiceError(
            "OpenRouter returned invalid catalogue data."
        ) from exc
        
