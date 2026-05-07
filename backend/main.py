from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from app import db
from app.config import settings
from app.graph import get_graph_mermaid, run_note_insight_graph
from app.schemas import GraphPreviewOut, HealthOut, NoteCreate, NoteOut, NoteUpdate, StatsOut


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="MindWall API",
    description="会读心的 AI 便签墙后端：SQLite 持久化 + LangGraph LLM 工作流。",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def to_note_out(note: dict) -> NoteOut:
    return NoteOut(
        id=note["id"],
        content=note["content"],
        color=note.get("color") or "yellow",
        mood=note.get("mood"),
        tags=note.get("tags") or [],
        ai_feedback=note.get("ai_feedback"),
        ai_suggestion=note.get("ai_suggestion"),
        ai_question=note.get("ai_question"),
        ai_comment=note.get("ai_comment"),
        model_source=note.get("model_source"),
        model_name=note.get("model_name"),
        created_at=note["created_at"],
        updated_at=note["updated_at"],
    )


@app.get("/api/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut(
        status="ok",
        app=settings.app_name,
        model_provider=settings.llm_provider,
        model_name=settings.model_name,
        fallback_enabled=settings.enable_llm_fallback,
    )


@app.get("/api/notes", response_model=list[NoteOut])
def list_notes(limit: int = Query(default=100, ge=1, le=500)) -> list[NoteOut]:
    return [to_note_out(note) for note in db.list_notes(limit=limit)]


@app.post("/api/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
async def create_note(payload: NoteCreate) -> NoteOut:
    note_id = db.create_note(payload.content, payload.color)
    # The graph performs the LLM call, then writes the feedback back to SQLite.
    await asyncio.to_thread(run_note_insight_graph, note_id)
    note = db.get_note(note_id)
    if note is None:
        raise HTTPException(status_code=500, detail="便签创建后读取失败")
    return to_note_out(note)


@app.put("/api/notes/{note_id}", response_model=NoteOut)
async def update_note(note_id: int, payload: NoteUpdate) -> NoteOut:
    note = db.update_note(note_id, content=payload.content, color=payload.color)
    if note is None:
        raise HTTPException(status_code=404, detail="便签不存在")

    if payload.reanalyze:
        await asyncio.to_thread(run_note_insight_graph, note_id)
        note = db.get_note(note_id)
        if note is None:
            raise HTTPException(status_code=404, detail="便签不存在")

    return to_note_out(note)


@app.post("/api/notes/{note_id}/reanalyze", response_model=NoteOut)
async def reanalyze_note(note_id: int) -> NoteOut:
    if db.get_note(note_id) is None:
        raise HTTPException(status_code=404, detail="便签不存在")
    await asyncio.to_thread(run_note_insight_graph, note_id)
    note = db.get_note(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="便签不存在")
    return to_note_out(note)


@app.delete("/api/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int) -> None:
    ok = db.delete_note(note_id)
    if not ok:
        raise HTTPException(status_code=404, detail="便签不存在")


@app.get("/api/stats", response_model=StatsOut)
def get_stats() -> StatsOut:
    return StatsOut(**db.stats())


@app.get("/api/graph/preview", response_model=GraphPreviewOut)
def graph_preview() -> GraphPreviewOut:
    return GraphPreviewOut(mermaid=get_graph_mermaid())
