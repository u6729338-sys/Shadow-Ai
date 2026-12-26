
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth_dependencies import get_current_user
from app.auth_models import User
from app.database import get_db
from app.memory_schemas import (
    MemoryCreate,
    MemoryUpdate,
    MemoryResponse,
)
from app.services.memory_service import (
    save_memory,
    get_memories,
    update_memory,
    delete_memory,
)


router = APIRouter(
    prefix="/api/v1/memories",
    tags=["Memory"],
)


@router.post("/", response_model=MemoryResponse, status_code=201)
def create_memory(
    data: MemoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return save_memory(
            db=db,
            user_id=current_user.id,
            content=data.content,
            category=data.category,
            source="user",
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get("/", response_model=list[MemoryResponse])
def list_memories(
    category: str | None = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_memories(
            db=db,
            user_id=current_user.id,
            category=category,
            limit=limit,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.put("/{memory_id}", response_model=MemoryResponse)
def edit_memory(
    memory_id: int,
    data: MemoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return update_memory(
            db=db,
            user_id=current_user.id,
            memory_id=memory_id,
            content=data.content,
            category=data.category,
        )
    except ValueError as exc:
        status_code = (
            404
            if str(exc) == "Memory not found."
            else 400
        )
        raise HTTPException(
            status_code=status_code,
            detail=str(exc),
        ) from exc


@router.delete("/{memory_id}")
def remove_memory(
    memory_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_memory(
        db=db,
        user_id=current_user.id,
        memory_id=memory_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Memory not found.",
        )

    return {
        "message": "Memory deleted.",
        "memory_id": memory_id,
    }
