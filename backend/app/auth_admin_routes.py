
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth_dependencies import get_current_user
from app.auth_models import User
from app.auth_schemas import AuthEventPage, AuthEventResponse
from app.database import get_db
from app.services.auth_audit_query_service import get_auth_events
from app.services.auth_audit_service import verify_auth_event_chain


router = APIRouter(
    prefix="/api/v1/admin/auth",
    tags=["authentication administration"],
)


def require_owner(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_owner:
        raise HTTPException(
            status_code=403,
            detail="Owner permission required.",
        )

    return current_user


@router.get(
    "/events",
    response_model=AuthEventPage,
)
def list_auth_events(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    event_type: str | None = Query(
        default=None,
        max_length=64,
    ),
    db: Session = Depends(get_db),
    owner: User = Depends(require_owner),
):
    try:
        events, total = get_auth_events(
            db=db,
            limit=limit,
            offset=offset,
            event_type=event_type,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return AuthEventPage(
        items=[
            AuthEventResponse.model_validate(event)
            for event in events
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/integrity")
def check_auth_event_integrity(
    db: Session = Depends(get_db),
    owner: User = Depends(require_owner),
):
    return verify_auth_event_chain(db)
