from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonStorage:
    def __init__(self) -> None:
        root = Path(__file__).resolve().parents[2]
        self.data_dir = root / "data"
        self.tasks_path = self.data_dir / "tasks.json"
        self.settings_path = self.data_dir / "settings.json"
        self._ensure_base_files()

    def _ensure_base_files(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.tasks_path.exists():
            self.tasks_path.write_text("[]", encoding="utf-8")
        if not self.settings_path.exists():
            self.settings_path.write_text('{"theme": "light"}', encoding="utf-8")

    def _load_json(self, path: Path, fallback: Any) -> Any:
        try:
            raw = path.read_text(encoding="utf-8")
            return json.loads(raw)
        except (OSError, json.JSONDecodeError):
            return fallback

    def _save_json(self, path: Path, value: Any) -> None:
        text = json.dumps(value, ensure_ascii=True, indent=2)
        path.write_text(text, encoding="utf-8")

    def load_tasks(self) -> list[dict[str, Any]]:
        data = self._load_json(self.tasks_path, fallback=[])
        return data if isinstance(data, list) else []

    def save_tasks(self, tasks: list[dict[str, Any]]) -> None:
        self._save_json(self.tasks_path, tasks)

    def load_settings(self) -> dict[str, Any]:
        data = self._load_json(self.settings_path, fallback={"theme": "light"})
        if not isinstance(data, dict):
            return {"theme": "light"}
        return data

    def save_settings(self, settings: dict[str, Any]) -> None:
        self._save_json(self.settings_path, settings)
