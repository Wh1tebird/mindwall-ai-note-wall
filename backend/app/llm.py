from __future__ import annotations

import json
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import settings
from app.prompts import SYSTEM_PROMPT, build_user_prompt

ALLOWED_COLORS = {"yellow", "pink", "blue", "green", "purple", "orange"}


def get_llm() -> ChatOpenAI:
    """Create an OpenAI-compatible chat model.

    ChatOpenAI supports passing api_key and base_url directly, which lets this
    project work with OpenAI or providers that expose an OpenAI-compatible
    endpoint.
    """
    if settings.llm_provider.lower() != "openai":
        raise RuntimeError(f"暂不支持的 LLM_PROVIDER: {settings.llm_provider}")

    if not settings.openai_api_key:
        raise RuntimeError("缺少 OPENAI_API_KEY。请在 .env 中配置 API Key。")

    kwargs: dict[str, Any] = {
        "model": settings.model_name,
        "api_key": settings.openai_api_key,
        "temperature": settings.llm_temperature,
        "timeout": settings.llm_timeout,
        "max_retries": 2,
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return ChatOpenAI(**kwargs)


def extract_json_object(text: str) -> dict[str, Any]:
    """Extract and parse the first JSON object from an LLM response."""
    if not text:
        raise ValueError("LLM 返回为空")

    cleaned = text.strip()
    # Remove common fenced code wrappers.
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        return json.loads(cleaned[start : end + 1])


def normalize_insight(data: dict[str, Any], *, raw: str | None, model_source: str, error: str | None = None) -> dict[str, Any]:
    tags = data.get("tags") or []
    if not isinstance(tags, list):
        tags = [str(tags)]
    tags = [str(tag).strip() for tag in tags if str(tag).strip()][:5]

    color = str(data.get("color") or "yellow").strip().lower()
    if color not in ALLOWED_COLORS:
        color = "yellow"

    return {
        "mood": str(data.get("mood") or "线索还少，但值得记录").strip()[:60],
        "tags": tags,
        "insight": str(data.get("insight") or "这张便签提供的线索还不多，但它已经开始帮你把脑子里的东西放到可观察的位置上。")[:360],
        "suggestion": str(data.get("suggestion") or "先选一个 15 分钟内能完成的小动作，让这张便签从想法变成推进。")[:220],
        "question": str(data.get("question") or "这张便签背后，你最想解决的一个小问题是什么？")[:180],
        "funny_comment": str(data.get("funny_comment") or "你的大脑刚刚成功把一条弹幕贴到了墙上。")[:180],
        "color": color,
        "model_source": model_source,
        "model_name": settings.model_name if model_source == "llm" else None,
        "raw": raw,
        "error": error,
    }


def fallback_insight(current_note: dict[str, Any], history: list[dict[str, Any]], error: str | None = None) -> dict[str, Any]:
    """A deterministic fallback so reviewers can still see the UI without a key.

    The README makes clear that configuring an API key is the intended path for
    the assignment's LLM requirement.
    """
    content = (current_note.get("content") or "").lower()
    all_text = " ".join([content] + [(item.get("content") or "").lower() for item in history])

    tags: list[str] = []
    mood = "线索还少，但正在变清晰"
    color = "yellow"

    keyword_map = [
        (("ddl", "deadline", "截止", "交", "项目", "作业", "面试"), "任务压力", "有点紧绷但想推进", "orange"),
        (("焦虑", "烦", "累", "崩", "emo", "压力", "睡不着"), "情绪波动", "有点累，需要降噪", "pink"),
        (("学习", "代码", "编程", "复习", "看书", "算法"), "学习成长", "想进步，但需要节奏", "blue"),
        (("运动", "跑步", "健身", "吃", "睡", "休息"), "生活状态", "身体在提醒你照顾它", "green"),
        (("想法", "灵感", "创意", "产品", "设计"), "灵感整理", "脑子里有东西在冒泡", "purple"),
    ]

    for keywords, tag, found_mood, found_color in keyword_map:
        if any(word in all_text for word in keywords):
            tags.append(tag)
            mood = found_mood
            color = found_color

    if not tags:
        tags = ["随手记录"]

    history_hint = ""
    if history:
        history_hint = f"我还看到你最近已经写了 {len(history)} 张便签，说明这些想法不是突然出现，而是在慢慢形成一条线。"

    data = {
        "mood": mood,
        "tags": tags[:5],
        "insight": f"这张便签像是在提醒你：现在最重要的不是把所有事情一次性想明白，而是先把脑子里的信号摆到明处。{history_hint}",
        "suggestion": "现在就挑一个最小动作做 15 分钟：写一行、删一项、查一个资料，别让便签只停在墙上。",
        "question": "这张便签里，哪一个词最能代表你现在真正卡住的地方？",
        "funny_comment": "你的便签墙刚刚收到一条来自大脑前台的工单。",
        "color": color,
    }
    return normalize_insight(data, raw=None, model_source="fallback", error=error)


def generate_insight(current_note: dict[str, Any], history: list[dict[str, Any]]) -> tuple[dict[str, Any], str, str | None]:
    """Return (insight, prompt_preview, raw_response)."""
    prompt = build_user_prompt(current_note, history)

    try:
        llm = get_llm()
        response = llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )
        raw = str(getattr(response, "content", response))
        parsed = extract_json_object(raw)
        insight = normalize_insight(parsed, raw=raw, model_source="llm")
        return insight, prompt[:1000], raw
    except Exception as exc:  # noqa: BLE001 - fallback intentionally catches provider/runtime errors.
        if not settings.enable_llm_fallback:
            raise
        insight = fallback_insight(current_note, history, error=str(exc))
        return insight, prompt[:1000], None
