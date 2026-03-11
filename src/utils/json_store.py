"""Shared JSON file persistence helper."""

import json
from pathlib import Path


class JSONFileStore:
    """Mixin providing _load/_save backed by a JSON file."""

    _file: Path

    def _load(self) -> list[dict]:
        if self._file.exists():
            return json.loads(self._file.read_text(encoding="utf-8"))
        return []

    def _save(self, data: list[dict]) -> None:
        self._file.parent.mkdir(parents=True, exist_ok=True)
        self._file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
