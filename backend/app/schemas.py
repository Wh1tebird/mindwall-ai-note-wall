from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, Field, field_validator


class NoteCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=1200)
    color: Optional[str] = Field(default=None, max_length=32)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("便签内容不能为空")
        return value


class NoteUpdate(BaseModel):
    content: Optional[str] = Field(default=None, min_length=1, max_length=1200)
    color: Optional[str] = Field(default=None, max_length=32)
    reanalyze: bool = False

    @field_validator("content")
    @classmethod
    def strip_optional_content(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("便签内容不能为空")
        return value


class Insight(BaseModel):
    mood: str = "暂未分析"
    tags: List[str] = Field(default_factory=list)
    insight: str = ""
    suggestion: str = ""
    question: str = ""
    funny_comment: str = ""
    color: str = "yellow"
    model_source: str = "unknown"
    model_name: str | None = None
    raw: str | None = None
    error: str | None = None


class NoteOut(BaseModel):
    id: int
    content: str
    color: str
    mood: str | None = None
    tags: List[str] = Field(default_factory=list)
    ai_feedback: str | None = None
    ai_suggestion: str | None = None
    ai_question: str | None = None
    ai_comment: str | None = None
    model_source: str | None = None
    model_name: str | None = None
    created_at: str
    updated_at: str


class StatsOut(BaseModel):
    total_notes: int
    recent_tags: List[str]
    latest_mood: str | None = None


class HealthOut(BaseModel):
    status: str
    app: str
    model_provider: str
    model_name: str
    fallback_enabled: bool


class GraphPreviewOut(BaseModel):
    mermaid: str


class ErrorOut(BaseModel):
    detail: str | dict[str, Any]
