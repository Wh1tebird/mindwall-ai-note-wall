from __future__ import annotations

from typing import Any
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph

from app import db
from app.config import settings
from app.llm import generate_insight


class NoteGraphState(TypedDict, total=False):
    note_id: int
    current_note: dict[str, Any]
    history: list[dict[str, Any]]
    insight: dict[str, Any]
    prompt_preview: str
    raw_response: str | None
    error: str | None


def load_context_node(state: NoteGraphState) -> NoteGraphState:
    note_id = state["note_id"]
    current_note = db.get_note(note_id)
    if current_note is None:
        raise ValueError(f"Note {note_id} 不存在")

    history = db.recent_notes(
        limit=settings.max_history_notes,
        exclude_note_id=note_id,
    )
    return {"current_note": current_note, "history": history}


def generate_insight_node(state: NoteGraphState) -> NoteGraphState:
    insight, prompt_preview, raw_response = generate_insight(
        state["current_note"],
        state.get("history", []),
    )
    return {
        "insight": insight,
        "prompt_preview": prompt_preview,
        "raw_response": raw_response,
        "error": insight.get("error"),
    }


def save_insight_node(state: NoteGraphState) -> NoteGraphState:
    note_id = state["note_id"]
    insight = state["insight"]
    updated_note = db.update_note_insight(note_id, insight)
    db.record_llm_run(
        note_id=note_id,
        provider=settings.llm_provider,
        model_name=insight.get("model_name"),
        prompt_preview=state.get("prompt_preview", ""),
        raw_response=state.get("raw_response"),
        parsed_json=insight,
        error=state.get("error"),
    )
    return {"current_note": updated_note or state["current_note"]}


def build_note_graph():
    builder = StateGraph(NoteGraphState)
    builder.add_node("load_context", load_context_node)
    builder.add_node("generate_insight", generate_insight_node)
    builder.add_node("save_insight", save_insight_node)

    builder.add_edge(START, "load_context")
    builder.add_edge("load_context", "generate_insight")
    builder.add_edge("generate_insight", "save_insight")
    builder.add_edge("save_insight", END)
    return builder.compile()


note_graph = build_note_graph()


def run_note_insight_graph(note_id: int) -> dict[str, Any]:
    return note_graph.invoke({"note_id": note_id})


def get_graph_mermaid() -> str:
    return note_graph.get_graph().draw_mermaid()
