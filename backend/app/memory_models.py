
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


def memory_utc_now():
    return datetime.now(timezone.utc)


class Memory(Base):
    __tablename__ = "memories"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    category = Column(
        String(50),
        nullable=False,
        default="general",
        index=True,
    )

    content = Column(Text, nullable=False)

    source = Column(
        String(50),
        nullable=False,
        default="conversation",
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=memory_utc_now,
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=memory_utc_now,
        onupdate=memory_utc_now,
    )

    owner = relationship(
        "User",
        back_populates="memories",
    )
