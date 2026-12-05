
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MemoryCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=5000,
    )

    category: str = Field(
        default="general",
        max_length=50,
    )


class MemoryUpdate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=5000,
    )

    category: str | None = Field(
        default=None,
        max_length=50,
    )


class MemoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    category: str
    source: str
    created_at: datetime
    updated_at: datetime
