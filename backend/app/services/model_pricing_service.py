
from app.services.model_service import (
    ModelServiceError,
    get_available_models,
)


class ModelPricingError(Exception):
    """Raised when model pricing cannot be safely verified."""


async def get_verified_model(model_id: str) -> dict:
    """
    Find an exact model ID in the provider catalogue and return
    its pricing in the format expected by usage_policy.
    """
    if not isinstance(model_id, str) or not model_id.strip():
        raise ModelPricingError("A valid model ID is required.")

    requested_id = model_id.strip()

    try:
        models = await get_available_models(
            search=requested_id,
            limit=100,
        )
    except ModelServiceError as exc:
        raise ModelPricingError(
            "Could not verify model pricing because the model catalogue "
            "is unavailable."
        ) from exc

    for model in models:
        if model.get("id") == requested_id:
            return {
                "id": requested_id,
                "pricing": {
                    "prompt": model.get("prompt_price"),
                    "completion": model.get("completion_price"),
                },
            }

    raise ModelPricingError(
        f"Model '{requested_id}' was not found in the provider catalogue."
    )
