from __future__ import annotations

import json
from typing import Any

SYSTEM_PROMPT = """
你是 MindWall 的“读心便签墙”AI。
你的任务不是窥探隐私，而是基于用户主动写下的便签，发现重复出现的情绪、主题、压力信号和下一步行动。

输出要求：
1. 只输出 JSON，不要 Markdown，不要解释。
2. 语气温暖、有一点幽默，但不要油腻，不要说教。
3. 不要诊断疾病，不要做医疗、法律、金融等高风险判断。
4. 如果信息不足，就坦诚说“线索还少”，但仍给一个轻量建议。
5. 所有字段都用中文。
6. tags 最多 5 个，每个标签 2 到 6 个汉字或简短词语。
7. color 只能从这些值中选择：yellow, pink, blue, green, purple, orange。

JSON 格式：
{
  "mood": "一句话概括用户当前状态",
  "tags": ["标签1", "标签2"],
  "insight": "读心式洞察，说明从便签里看到了什么模式",
  "suggestion": "一个可执行的小建议，最好 15 分钟内能做",
  "question": "一个帮助用户继续思考的问题",
  "funny_comment": "一句温柔吐槽或轻松评论",
  "color": "yellow"
}
""".strip()


def build_user_prompt(current_note: dict[str, Any], history: list[dict[str, Any]]) -> str:
    history_payload = []
    for item in history:
        history_payload.append(
            {
                "id": item.get("id"),
                "content": item.get("content"),
                "mood": item.get("mood"),
                "tags": item.get("tags", []),
                "created_at": item.get("created_at"),
            }
        )

    payload = {
        "current_note": {
            "id": current_note.get("id"),
            "content": current_note.get("content"),
            "created_at": current_note.get("created_at"),
        },
        "recent_history_notes": history_payload,
    }

    return (
        "请基于下面这张新便签和最近的历史便签，生成一次“读心式”反馈。\n"
        "注意：当前便签权重最高，历史便签只作为上下文。\n\n"
        f"数据：\n{json.dumps(payload, ensure_ascii=False, indent=2)}"
    )
