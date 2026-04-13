from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


VALID_CATEGORIES = {"work", "personal"}


@dataclass
class Task:
    id: str
    title: str
    category: str = "personal"
    is_done: bool = False
    created_at: str = ""
    updated_at: str = ""

    @staticmethod
    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def create(cls, title: str, category: str) -> "Task":
        now = cls.now_iso()
        safe_category = category if category in VALID_CATEGORIES else "personal"
        return cls(
            id=str(uuid4()),
            title=title.strip(),
            category=safe_category,
            is_done=False,
            created_at=now,
            updated_at=now,
        )

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Task":
        category = payload.get("category", "personal")
        if category not in VALID_CATEGORIES:
            category = "personal"
        return cls(
            id=str(payload.get("id", uuid4())),
            title=str(payload.get("title", "")).strip(),
            category=category,
            is_done=bool(payload.get("is_done", False)),
            created_at=str(payload.get("created_at", cls.now_iso())),
            updated_at=str(payload.get("updated_at", cls.now_iso())),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "is_done": self.is_done,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
