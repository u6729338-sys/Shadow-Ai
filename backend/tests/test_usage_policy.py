
import pytest

from app.services.usage_policy import (
    UsagePolicyError,
    classify_model_pricing,
    ensure_model_allowed,
)


def make_model(prompt="0", completion="0"):
    return {
        "id": "test/model",
        "pricing": {
            "prompt": prompt,
            "completion": completion,
        },
    }


def test_zero_priced_model_is_classified_as_free():
    model = make_model("0", "0")

    assert classify_model_pricing(model) == "free"


def test_paid_model_is_classified_as_paid():
    model = make_model("0.000001", "0.000002")

    assert classify_model_pricing(model) == "paid"


def test_missing_pricing_is_classified_as_unknown():
    model = {"id": "test/model"}

    assert classify_model_pricing(model) == "unknown"


def test_missing_output_price_is_classified_as_unknown():
    model = {
        "id": "test/model",
        "pricing": {"prompt": "0"},
    }

    assert classify_model_pricing(model) == "unknown"


def test_invalid_price_is_classified_as_unknown():
    model = make_model("not-a-price", "0")

    assert classify_model_pricing(model) == "unknown"


def test_negative_price_is_classified_as_unknown():
    model = make_model("-0.01", "0")

    assert classify_model_pricing(model) == "unknown"


def test_free_model_is_allowed():
    model = make_model("0", "0")

    assert ensure_model_allowed(model) is True


def test_paid_model_is_blocked():
    model = make_model("0.000001", "0.000002")

    with pytest.raises(UsagePolicyError, match="Paid model usage"):
        ensure_model_allowed(model)


def test_unknown_pricing_model_is_blocked():
    model = {"id": "test/model"}

    with pytest.raises(UsagePolicyError, match="could not be verified"):
        ensure_model_allowed(model)


def test_non_dictionary_model_is_blocked():
    with pytest.raises(UsagePolicyError, match="could not be verified"):
        ensure_model_allowed(None)
