
from sqlalchemy.orm import Session

from app.auth_models import AuthEvent


ALLOWED_AUTH_EVENTS = {
    "owner_setup",
    "login_success",
    "login_failure",
    "refresh_success",
    "refresh_reuse",
    "logout",
    "logout_all",
}


def record_auth_event(
    db: Session,
    event_type: str,
    user_id: int | None = None,
) -> AuthEvent:
    if event_type not in ALLOWED_AUTH_EVENTS:
        raise ValueError("Unsupported authentication event.")

    event = AuthEvent(
        user_id=user_id,
        event_type=event_type,
    )

    db.add(event)

    return event
