
from decimal import Decimal, InvalidOperation


class UsagePolicyError(Exception):
    """Raised when a model does not satisfy SHADOW's usage policy."""


def _read_price(value):
    """
    Convert a provider price into Decimal.

    Returns None when the price is missing or invalid.
    """
    if value is None or isinstance(value, bool):
        return None

    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None

    if not price.is_finite() or price < 0:
        return None

    return price


def classify_model_pricing(model):
    """
    Classify a model using its provider pricing metadata.

    Expected model format:
    {
        "id": "provider/model",
        "pricing": {
            "prompt": "0",
            "completion": "0"
        }
    }

    Returns: "free", "paid", or "unknown".
    """
    if not isinstance(model, dict):
        return "unknown"

    pricing = model.get("pricing")

    if not isinstance(pricing, dict):
        return "unknown"

    prompt_price = _read_price(pricing.get("prompt"))
    completion_price = _read_price(pricing.get("completion"))

    if prompt_price is None or completion_price is None:
        return "unknown"

    if prompt_price == 0 and completion_price == 0:
        return "free"

    return "paid"


def ensure_model_allowed(model):
    """
    Allow only models whose input and output prices are
    explicitly reported as zero.

    Paid and unknown-price models are blocked until SHADOW
    has a secure, user-approved paid-usage system.
    """
    model_id = (
        model.get("id", "unknown")
        if isinstance(model, dict)
        else "unknown"
    )

    pricing_status = classify_model_pricing(model)

    if pricing_status == "free":
        return True

    if pricing_status == "paid":
        raise UsagePolicyError(
            f"Model '{model_id}' is paid. "
            "Paid model usage is currently disabled."
        )

    raise UsagePolicyError(
        f"Pricing for model '{model_id}' could not be verified. "
        "SHADOW blocked this model to prevent unexpected charges."
    )
