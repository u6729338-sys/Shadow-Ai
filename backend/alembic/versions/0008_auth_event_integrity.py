
"""Add hash-chain integrity to authentication audit events.

Revision ID: 0008_auth_event_integrity
Revises: 0007_auth_events
"""

import hashlib
import json

from alembic import op
import sqlalchemy as sa


revision = "0008_auth_event_integrity"
down_revision = "0007_auth_events"
branch_labels = None
depends_on = None

GENESIS_HASH = "0" * 64


def _canonical_payload(
    user_id,
    event_type,
    created_at,
    previous_hash,
):
    if hasattr(created_at, "isoformat"):
        created_at = created_at.isoformat()

    payload = {
        "user_id": user_id,
        "event_type": event_type,
        "created_at": created_at,
        "previous_hash": previous_hash,
    }

    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def upgrade():
    op.add_column(
        "auth_events",
        sa.Column(
            "previous_hash",
            sa.String(length=64),
            nullable=True,
        ),
    )

    op.add_column(
        "auth_events",
        sa.Column(
            "event_hash",
            sa.String(length=64),
            nullable=True,
        ),
    )

    connection = op.get_bind()

    events = connection.execute(
        sa.text(
            """
            SELECT id, user_id, event_type, created_at
            FROM auth_events
            ORDER BY id ASC
            """
        )
    ).mappings().all()

    previous_hash = GENESIS_HASH

    for row in events:
        payload = _canonical_payload(
            row["user_id"],
            row["event_type"],
            row["created_at"],
            previous_hash,
        )

        current_hash = hashlib.sha256(payload).hexdigest()

        connection.execute(
            sa.text(
                """
                UPDATE auth_events
                SET previous_hash = :previous_hash,
                    event_hash = :event_hash
                WHERE id = :event_id
                """
            ),
            {
                "previous_hash": previous_hash,
                "event_hash": current_hash,
                "event_id": row["id"],
            },
        )

        previous_hash = current_hash

    # SQLite requires batch table recreation for this operation.
    with op.batch_alter_table("auth_events") as batch_op:
        batch_op.alter_column(
            "previous_hash",
            existing_type=sa.String(length=64),
            nullable=False,
        )

        batch_op.alter_column(
            "event_hash",
            existing_type=sa.String(length=64),
            nullable=False,
        )

    op.create_index(
        "ix_auth_events_event_hash",
        "auth_events",
        ["event_hash"],
        unique=True,
    )


def downgrade():
    op.drop_index(
        "ix_auth_events_event_hash",
        table_name="auth_events",
    )

    with op.batch_alter_table("auth_events") as batch_op:
        batch_op.drop_column("event_hash")
        batch_op.drop_column("previous_hash")
