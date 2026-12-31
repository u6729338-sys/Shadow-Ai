
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth_models import AuthEvent
from app.services.auth_audit_service import ALLOWED_AUTH_EVENTS


def get_auth_events(
    db: Session,
    limit: int = 50,
    offset: int = 0,
    event_type: str | None = None,
):
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    if offset < 0:
        raise ValueError("Offset cannot be negative.")

    query = db.query(AuthEvent)

    if event_type is not None:
        if event_type not in ALLOWED_AUTH_EVENTS:
            raise ValueError("Unsupported event type.")

        query = query.filter(
            AuthEvent.event_type == event_type
        )

    total = query.with_entities(
        func.count(AuthEvent.id)
    ).scalar() or 0

    items = (
        query
        .order_by(
            AuthEvent.created_at.desc(),
            AuthEvent.id.desc(),
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    return items, total
