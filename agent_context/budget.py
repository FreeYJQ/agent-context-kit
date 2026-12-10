"""Heuristic token estimation for mixed Chinese/English text."""

from __future__ import annotations

import math
import re
from typing import Iterable, Mapping

CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def estimate_tokens(text: str) -> int:
    """Rough estimate: CJK char = 1 token, ASCII = 1 token per 4 chars."""
    text = text or ""
    cjk = len(CJK_RE.findall(text))
    ascii_len = len(text) - cjk
    return cjk + math.ceil(ascii_len / 4)


def total_tokens(messages: Iterable[Mapping[str, object]]) -> int:
    return sum(estimate_tokens(str(message.get("content", ""))) for message in messages)
