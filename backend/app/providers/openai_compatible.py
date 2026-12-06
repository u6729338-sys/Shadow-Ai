
import httpx

from app.config import settings


class AIProviderError(Exception):
    """Raised when an AI provider request fails."""


async def generate_response(
    messages: list[dict],
    model_id: str | None = None,
) -> str:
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

        return content.strip()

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
        
