"""External store for oversized tool results (in-memory demo)."""

from __future__ import annotations

import uuid
from typing import Dict, Optional


class ExternalStore:
    def __init__(self) -> None:
        self._data: Dict[str, str] = {}

    def put(self, value: str) -> str:
        key = uuid.uuid4().hex
        self._data[key] = value
        return key

    def get(self, key: str) -> Optional[str]:
        return self._data.get(key)

    def size(self) -> int:
        return len(self._data)
