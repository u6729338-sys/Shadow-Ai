
from fastapi import APIRouter, HTTPException, Query

from app.services.model_service import (
    ModelServiceError,
    get_available_models,
)


router = APIRouter(
    prefix="/api/v1/models",
    tags=["Models"],
)


@router.get("/")
async def list_models(
    search: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=50, ge=1, le=100),
):
    try:
        models = await get_available_models(
            search=search,
            limit=limit,
        )

        return {
            "count": len(models),
            "models": models,
        }

    except ModelServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc
