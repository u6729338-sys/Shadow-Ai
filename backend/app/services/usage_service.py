
from decimal import Decimal, InvalidOperation

from app.models import UsageRecord


def _nonnegative_int(value):
    if isinstance(value, bool):
        return None

    try:
        result = int(value)
    except (TypeError, ValueError):
        return None

    if result < 0:
        return None

    return result


def _price(value):
    if value is None or isinstance(value, bool):
        return None

    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None

    if not result.is_finite() or result < 0:
        return None

    return result


def calculate_request_cost(
    usage,
    pricing,
):
    """
    Calculate USD cost from provider-reported token counts
    and verified per-token pricing.

    Returns None if any required value is unavailable.
    """
    if not isinstance(usage, dict):
        return None

    if not isinstance(pricing, dict):
        return None

    prompt_tokens = _nonnegative_int(
        usage.get("prompt_tokens")
    )
    completion_tokens = _nonnegative_int(
        usage.get("completion_tokens")
    )

    prompt_price = _price(pricing.get("prompt"))
    completion_price = _price(pricing.get("completion"))

    if (
        prompt_tokens is None
        or completion_tokens is None
        or prompt_price is None
        or completion_price is None
    ):
        return None

    prompt_cost = Decimal(prompt_tokens) * prompt_price
    completion_cost = Decimal(completion_tokens) * completion_price

    return prompt_cost + completion_cost


def record_usage(
    db,
    conversation_id,
    provider_result,
    verified_model,
):
    """
    Add one usage record to the current database transaction.

    The caller is responsible for committing or rolling back.
    """
    if not isinstance(provider_result, dict):
        raise ValueError("Provider usage result must be a dictionary.")

    if not isinstance(verified_model, dict):
        raise ValueError("Verified model data must be a dictionary.")

    model_id = verified_model.get("id")

    if not isinstance(model_id, str) or not model_id.strip():
        raise ValueError("Verified model ID is missing.")

    provider_model_id = provider_result.get("model_id")

    # Do not calculate cost using one model's pricing if the provider
    # reports that it actually served a different model.
    model_matches = (
        provider_model_id == model_id
        if isinstance(provider_model_id, str)
        else False
    )

    usage = {
        "prompt_tokens": provider_result.get("prompt_tokens"),
        "completion_tokens": provider_result.get("completion_tokens"),
    }

    pricing = verified_model.get("pricing")

    cost = (
        calculate_request_cost(usage, pricing)
        if model_matches
        else None
    )

    prompt_tokens = _nonnegative_int(
        provider_result.get("prompt_tokens")
    )
    completion_tokens = _nonnegative_int(
        provider_result.get("completion_tokens")
    )
    total_tokens = _nonnegative_int(
        provider_result.get("total_tokens")
    )

    if total_tokens is None:
        if prompt_tokens is not None and completion_tokens is not None:
            total_tokens = prompt_tokens + completion_tokens

    provider_name = provider_result.get("provider")

    if not isinstance(provider_name, str) or not provider_name.strip():
        provider_name = "unknown"

    record = UsageRecord(
        conversation_id=conversation_id,
        provider=provider_name,
        model_id=model_id,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=total_tokens,
        cost_usd=cost,
        cost_status=(
            "verified"
            if cost is not None
            else "unavailable"
        ),
    )

    db.add(record)
    db.flush()

    return record
