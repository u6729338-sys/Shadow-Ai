
from sqlalchemy.orm import Session

from app.memory_models import Memory


ALLOWED_CATEGORIES = {
    "general",
    "preference",
    "project",
    "goal",
    "instruction",
    "important",
}


def save_memory(
    db: Session,
    user_id: int,
    content: str,
    category: str = "general",
    source: str = "conversation",
) -> Memory:
    content = content.strip()
    category = category.strip().lower()
    source = source.strip().lower()

    if not content:
        raise ValueError("Memory content cannot be empty.")

    if len(content) > 5000:
        raise ValueError("Memory content is too long.")

    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Invalid memory category.")

    memory = Memory(
        user_id=user_id,
        content=content,
        category=category,
        source=source[:50],
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory


def get_memories(
    db: Session,
    user_id: int,
    category: str | None = None,
    limit: int = 100,
) -> list[Memory]:
    query = db.query(Memory).filter(
        Memory.user_id == user_id
    )

    if category:
        category = category.strip().lower()

        if category not in ALLOWED_CATEGORIES:
            raise ValueError("Invalid memory category.")

        query = query.filter(Memory.category == category)

    limit = max(1, min(limit, 200))

    return (
        query.order_by(Memory.updated_at.desc())
        .limit(limit)
        .all()
    )


def update_memory(
    db: Session,
    user_id: int,
    memory_id: int,
    content: str,
    category: str | None = None,
) -> Memory:
    memory = (
        db.query(Memory)
        .filter(
            Memory.id == memory_id,
            Memory.user_id == user_id,
        )
        .first()
    )

    if memory is None:
        raise ValueError("Memory not found.")

    content = content.strip()

    if not content:
        raise ValueError("Memory content cannot be empty.")

    if len(content) > 5000:
        raise ValueError("Memory content is too long.")

    memory.content = content

    if category is not None:
        category = category.strip().lower()

        if category not in ALLOWED_CATEGORIES:
            raise ValueError("Invalid memory category.")

        memory.category = category

    db.commit()
    db.refresh(memory)

    return memory


def delete_memory(
    db: Session,
    user_id: int,
    memory_id: int,
) -> bool:
    memory = (
        db.query(Memory)
        .filter(
            Memory.id == memory_id,
            Memory.user_id == user_id,
        )
        .first()
    )

    if memory is None:
        return False

    db.delete(memory)
    db.commit()

    return True
