from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.output import OutputCategory


class OutputCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    category: OutputCategory = OutputCategory.OTHER
    task_id: Optional[int] = None
    url: str = ""
    value_note: str = ""


class OutputUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[OutputCategory] = None
    task_id: Optional[int] = None
    url: Optional[str] = None
    value_note: Optional[str] = None


class OutputResponse(BaseModel):
    id: int
    title: str
    description: str
    category: OutputCategory
    task_id: Optional[int] = None
    task_title: Optional[str] = None
    url: str
    value_note: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class OutputStats(BaseModel):
    total: int
    by_category: dict
