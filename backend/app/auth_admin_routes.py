
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth_dependencies import get_current_user
from app.auth_models import User
from app.auth_schemas import (
    AuthCheckpointVerificationRequest,
    AuthEventPage,
    AuthEventResponse,
)
from app.database import get_db
from app.services.auth_audit_query_service import get_auth_events
from app.services.auth_audit_service import verify_auth_event_chain
from app.services.auth_checkpoint_service import (
    create_audit_checkpoint,
    verify_audit_checkpoint,
)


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


@router.get("/integrity/checkpoint")
def export_auth_integrity_checkpoint(
    db: Session = Depends(get_db),
    owner: User = Depends(require_owner),
):
    try:
        return create_audit_checkpoint(db)

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail="Audit checkpoint signing is not configured.",
        ) from exc


@router.post("/integrity/checkpoint/verify")
def verify_external_auth_checkpoint(
    data: AuthCheckpointVerificationRequest,
    db: Session = Depends(get_db),
    owner: User = Depends(require_owner),
):
    try:
        return verify_audit_checkpoint(
            db=db,
            checkpoint={
                "checkpoint": data.checkpoint,
                "signature": data.signature,
            },
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail="Audit checkpoint verification is not configured.",
        ) from exc
