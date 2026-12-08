
from decimal import Decimal

from app.models import UsageRecord


def get_usage_summary(db):
    """
    Summarize recorded usage.

    Token totals include only values reported and saved by the provider.
    Cost totals include only records marked as verified.
    """
    records = db.query(UsageRecord).all()

    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_tokens = 0

    known_prompt_records = 0
    known_completion_records = 0
    known_total_records = 0

    verified_cost = Decimal("0")
    verified_cost_records = 0
    unavailable_cost_records = 0

    for record in records:
        if record.prompt_tokens is not None:
            total_prompt_tokens += record.prompt_tokens
            known_prompt_records += 1

        if record.completion_tokens is not None:
            total_completion_tokens += record.completion_tokens
            known_completion_records += 1

        if record.total_tokens is not None:
            total_tokens += record.total_tokens
            known_total_records += 1

        if (
            record.cost_status == "verified"
            and record.cost_usd is not None
        ):
            verified_cost += Decimal(str(record.cost_usd))
            verified_cost_records += 1
        else:
            unavailable_cost_records += 1

    return {
        "total_requests": len(records),
        "total_prompt_tokens": total_prompt_tokens,
        "total_completion_tokens": total_completion_tokens,
        "total_tokens": total_tokens,
        "known_prompt_token_records": known_prompt_records,
        "known_completion_token_records": known_completion_records,
        "known_total_token_records": known_total_records,
        "verified_cost_usd": verified_cost,
        "verified_cost_records": verified_cost_records,
        "unavailable_cost_records": unavailable_cost_records,
    }
