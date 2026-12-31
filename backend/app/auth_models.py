
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    event,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(
        String(80),
        unique=True,
        nullable=False,
        index=True,
    )

    password_hash = Column(String(255), nullable=False)

    is_owner = Column(Boolean, nullable=False, default=False)
    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    conversations = relationship(
        "Conversation",
        back_populates="owner",
    )

    memories = relationship(
        "Memory",
        back_populates="owner",
    )

    refresh_sessions = relationship(
        "RefreshSession",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    auth_events = relationship(
        "AuthEvent",
        back_populates="user",
    )


class RefreshSession(Base):
    __tablename__ = "refresh_sessions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    token_hash = Column(
        String(64),
        nullable=False,
        unique=True,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    revoked_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship(
        "User",
        back_populates="refresh_sessions",
    )


class AuthEvent(Base):
    __tablename__ = "auth_events"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    event_type = Column(
        String(64),
        nullable=False,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        index=True,
    )

    previous_hash = Column(
        String(64),
        nullable=False,
    )

    event_hash = Column(
        String(64),
        nullable=False,
        unique=True,
        index=True,
    )

    user = relationship(
        "User",
        back_populates="auth_events",
    )


@event.listens_for(AuthEvent, "before_update")
def prevent_auth_event_update(mapper, connection, target):
    raise ValueError("Authentication audit events cannot be updated.")


@event.listens_for(AuthEvent, "before_delete")
def prevent_auth_event_delete(mapper, connection, target):
    raise ValueError("Authentication audit events cannot be deleted.")
