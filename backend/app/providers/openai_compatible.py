
import httpx

from app.config import settings


class AIProviderError(Exception):
    """Raised when an AI provider request fails."""


def _optional_nonnegative_int(value):
    if isinstance(value, bool):
        return None

    try:
        result = int(value)
    except (TypeError, ValueError):
        return None

    if result < 0:
        return None

    return result


async def generate_response_with_usage(
    messages: list[dict],
    model_id: str | None = None,
) -> dict:
    """
    Generate a response and return provider-reported usage metadata.

    Missing usage fields remain None. SHADOW must not invent token
    counts or estimated costs when the provider omits them.
    """
    if not settings.AI_API_KEY or settings.AI_API_KEY == "YOUR_API_KEY_HERE":
        raise AIProviderError(
            "AI API key is not configured. Add it to backend/.env."
        )

    selected_model = (
        model_id.strip()
        if isinstance(model_id, str) and model_id.strip()
        else settings.AI_MODEL
    )

    url = f"{settings.AI_BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.AI_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": selected_model,
        "messages": messages,
        "temperature": 0.7,
    }

    try:
        async with httpx.AsyncClient(
            timeout=settings.AI_TIMEOUT
        ) as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload,
            )

        response.raise_for_status()
        data = response.json()

        content = data["choices"][0]["message"]["content"]

        if not isinstance(content, str) or not content.strip():
            raise AIProviderError(
                "The AI provider returned an empty response."
            )

        usage = data.get("usage")
        if not isinstance(usage, dict):
            usage = {}

        prompt_tokens = _optional_nonnegative_int(
            usage.get("prompt_tokens")
        )
        completion_tokens = _optional_nonnegative_int(
            usage.get("completion_tokens")
        )
        total_tokens = _optional_nonnegative_int(
            usage.get("total_tokens")
        )

        if total_tokens is None:
            if prompt_tokens is not None and completion_tokens is not None:
                total_tokens = prompt_tokens + completion_tokens

        returned_model = data.get("model")
        if not isinstance(returned_model, str) or not returned_model.strip():
            returned_model = selected_model

        return {
            "content": content.strip(),
            "provider": settings.AI_PROVIDER,
            "model_id": returned_model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
        }

    except httpx.TimeoutException as exc:
        raise AIProviderError(
            "The AI provider request timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise AIProviderError(
            f"The AI provider returned HTTP {exc.response.status_code}."
        ) from exc

    except httpx.RequestError as exc:
        raise AIProviderError(
            "Could not connect to the AI provider. Check the network and base URL."
        ) from exc

    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise AIProviderError(
            "The AI provider returned an unexpected response format."
        ) from exc


async def generate_response(
    messages: list[dict],
    model_id: str | None = None,
) -> str:
    """Compatibility wrapper returning only the assistant text."""
    result = await generate_response_with_usage(
        messages,
        model_id=model_id,
    )
    return result["content"]
    
