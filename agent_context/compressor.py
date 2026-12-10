"""Structured summary and three-level context degradation."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Mapping

from .budget import estimate_tokens, total_tokens

KEYWORDS = {
    "goal": ("目标", "需求", "goal"),
    "constraints": ("约束", "不能", "必须", "限制"),
    "decisions": ("决定", "选择", "方案"),
    "completed": ("完成", "已", "done"),
    "pending": ("待办", "未完成", "todo"),
    "entities": ("实体", "组件", "接口"),
    "risks": ("风险", "注意", "问题"),
    "open_questions": ("疑问", "确认", "待确认"),
    "next_step": ("下一步", "接下来", "next"),
}


@dataclass
class StructuredSummary:
    goal: str = ""
    constraints: str = ""
    decisions: List[str] = field(default_factory=list)
    completed: List[str] = field(default_factory=list)
    pending: List[str] = field(default_factory=list)
    entities: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    open_questions: List[str] = field(default_factory=list)
    next_step: str = ""

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)

    def to_prompt(self) -> str:
        lines = ["[结构化上下文摘要]"]
        if self.goal:
            lines.append(f"目标: {self.goal}")
        if self.constraints:
            lines.append(f"约束: {self.constraints}")
        for label, values in (
            ("已决定", self.decisions),
            ("已完成", self.completed),
            ("待办", self.pending),
            ("关键实体", self.entities),
            ("风险", self.risks),
            ("待确认", self.open_questions),
        ):
            if values:
                lines.append(f"{label}: " + "；".join(values[:5]))
        if self.next_step:
            lines.append(f"下一步: {self.next_step}")
        return "\n".join(lines)


def extractive_summary(messages: List[Mapping[str, object]]) -> StructuredSummary:
    """Deterministic extraction; no LLM calls and no invented facts."""
    summary = StructuredSummary()
    for message in messages:
        content = str(message.get("content", ""))
        for line in content.splitlines():
            line = line.strip("- ·* \t")
            if not line:
                continue
            for field_name, keywords in KEYWORDS.items():
                if not any(keyword in line for keyword in keywords):
                    continue
                if field_name in ("goal", "constraints", "next_step"):
                    if not getattr(summary, field_name):
                        setattr(summary, field_name, line[:120])
                else:
                    bucket = getattr(summary, field_name)
                    if line not in bucket and len(bucket) < 8:
                        bucket.append(line[:120])
    return summary


def compress(
    messages: List[Mapping[str, object]],
    max_tokens: int,
) -> Dict[str, object]:
    """Compress messages into a structured summary under the token budget."""
    if max_tokens <= 0:
        raise ValueError("max_tokens must be positive")

    before = total_tokens(messages)
    summary = extractive_summary(messages)
    prompt = summary.to_prompt()
    summary_tokens = estimate_tokens(prompt)

    if before <= max_tokens:
        return {
            "level": 0,
            "summary": summary,
            "kept_messages": messages,
            "dropped_count": 0,
            "tokens_before": before,
            "tokens_after": before,
        }

    if summary_tokens + estimate_tokens(str(messages[-1].get("content", ""))) <= max_tokens:
        level = 2
        kept = [messages[-1]]
    elif summary_tokens <= max_tokens:
        level = 3
        kept = []
    else:
        # Extreme case: truncate the structured prompt to fit.
        level = 3
        prompt = prompt[: max_tokens]
        summary = StructuredSummary(goal=prompt)
        kept = []

    after = estimate_tokens(prompt) + total_tokens(kept)
    return {
        "level": level,
        "summary": summary,
        "kept_messages": kept,
        "dropped_count": len(messages) - len(kept),
        "tokens_before": before,
        "tokens_after": after,
    }
