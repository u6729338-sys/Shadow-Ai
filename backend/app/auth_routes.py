
import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_dependencies import get_current_user
from app.auth_models import User
from app.auth_schemas import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.config import settings
from app.database import get_db
from app.services.auth_audit_service import record_auth_event
from app.services.auth_rate_limit import (
    RateLimiterUnavailable,
    check_login_allowed,
    record_login_failure,
    reset_login_failures,
)
from app.services.auth_service import (
    create_access_token,
    hash_password,
    verify_password_or_dummy,
)
from app.services.refresh_session_service import (
    RefreshSessionError,
    RefreshTokenReuseDetected,
    create_refresh_session,
    revoke_all_user_sessions,
    revoke_refresh_session,
    rotate_refresh_session,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["authentication"],
)

MIN_OWNER_KEY_LENGTH = 24
MIN_AUTH_SECRET_LENGTH = 32


def _rate_limit_unavailable():
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Login protection is temporarily unavailable.",
    )


def _build_token_response(
    db: Session,
    user: User,
    refresh_token: str | None = None,
) -> TokenResponse:
    try:
        if refresh_token is None:
            refresh_token, _ = create_refresh_session(db, user)

        access_token = create_access_token(user.id)
        db.commit()

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.AUTH_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )
    except Exception:
        db.rollback()
        raise


@router.post(
    "/setup-owner",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def setup_owner(
    data: RegisterRequest,
    owner_key: str | None = Header(
        default=None,
        alias="X-SHADOW-Owner-Key",
    ),
    db: Session = Depends(get_db),
):
    configured_key = settings.OWNER_SETUP_KEY
    secret_key = settings.AUTH_SECRET_KEY

    if (
        not configured_key
        or len(configured_key.encode("utf-8")) < MIN_OWNER_KEY_LENGTH
        or not secret_key
        or len(secret_key.encode("utf-8")) < MIN_AUTH_SECRET_LENGTH
    ):
        raise HTTPException(
            status_code=503,
            detail="Owner setup is not securely configured.",
        )

    if not owner_key or not hmac.compare_digest(
        owner_key,
        configured_key,
    ):
        raise HTTPException(
            status_code=403,
            detail="Owner setup authorization failed.",
        )

    existing_owner = (
        db.query(User)
        .filter(User.is_owner.is_(True))
        .first()
    )

    if existing_owner is not None:
        raise HTTPException(
            status_code=409,
            detail="Initial owner setup has already been completed.",
        )

    existing_user = (
        db.query(User)
        .filter(User.username == data.username)
        .first()
    )

    if existing_user is not None:
        raise HTTPException(
            status_code=409,
            detail="Username is already registered.",
        )

    try:
        user = User(
            username=data.username,
            password_hash=hash_password(data.password),
            is_owner=True,
            is_active=True,
        )

        db.add(user)
        db.flush()

        record_auth_event(
            db,
            "owner_setup",
            user.id,
        )

        return _build_token_response(db, user)

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Owner setup could not be completed.",
        ) from exc


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    client_host = request.client.host if request.client else None

    if not client_host:
        raise HTTPException(
            status_code=503,
            detail="Unable to verify the client connection.",
        )

    account_identifier = f"account:{data.username.strip().lower()}"
    ip_identifier = f"ip:{client_host}"

    try:
        account_wait = check_login_allowed(account_identifier)
        ip_wait = check_login_allowed(ip_identifier)

        retry_after = max(account_wait, ip_wait)

        if retry_after > 0:
            raise HTTPException(
                status_code=429,
                detail="Too many login attempts. Try again later.",
                headers={"Retry-After": str(retry_after)},
            )

        user = (
            db.query(User)
            .filter(User.username == data.username)
            .first()
        )

        password_valid = verify_password_or_dummy(
            data.password,
            user.password_hash if user is not None else None,
        )

        if (
            user is None
            or not user.is_active
            or not password_valid
        ):
            record_login_failure(account_identifier)
            record_login_failure(ip_identifier)

            record_auth_event(
                db,
                "login_failure",
                user.id if user is not None else None,
            )
            db.commit()

            raise HTTPException(
                status_code=401,
                detail="Invalid username or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        reset_login_failures(account_identifier)

    except RateLimiterUnavailable:
        _rate_limit_unavailable()

    record_auth_event(
        db,
        "login_success",
        user.id,
    )

    return _build_token_response(db, user)


@router.post("/refresh", response_model=TokenResponse)
def refresh_access_token(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    try:
        new_refresh_token, session = rotate_refresh_session(
            db,
            data.refresh_token,
        )

        user = session.user

        access_token = create_access_token(user.id)

        record_auth_event(
            db,
            "refresh_success",
            user.id,
        )

        db.commit()

        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.AUTH_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    except RefreshTokenReuseDetected as exc:
        record_auth_event(
            db,
            "refresh_reuse",
        )
        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Refresh token reuse detected. Please sign in again.",
        ) from exc

    except RefreshSessionError as exc:
        db.rollback()

        raise HTTPException(
            status_code=401,
            detail="Refresh token is invalid or expired.",
        ) from exc

    except Exception:
        db.rollback()
        raise


@router.post("/logout")
def logout(
    data: RefreshTokenRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    revoke_refresh_session(
        db,
        data.refresh_token,
        expected_user_id=current_user.id,
    )

    record_auth_event(
        db,
        "logout",
        current_user.id,
    )

    db.commit()

    return {"message": "Session signed out."}


@router.post("/logout-all")
def logout_all(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    revoked_count = revoke_all_user_sessions(
        db,
        current_user.id,
    )

    record_auth_event(
        db,
        "logout_all",
        current_user.id,
    )

    db.commit()

    return {
        "message": "All refresh sessions have been revoked.",
        "revoked_sessions": revoked_count,
    }


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user
