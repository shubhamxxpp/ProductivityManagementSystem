"""JSON based persistence layer."""
from __future__ import annotations

import json
import os
from typing import List

from .models import Task


class JSONStorage:
    """Stores tasks in a human readable JSON file."""

    def __init__(self, path: str = "data/tasks.json") -> None:
        self.path = path

    def load(self) -> List[Task]:
        if not os.path.exists(self.path):
            return []
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Corrupted data file '{self.path}': {exc}") from exc
        return [Task.from_dict(item) for item in raw]

    def save(self, tasks: List[Task]) -> None:
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump([t.to_dict() for t in tasks], fh, indent=2)
        os.replace(tmp, self.path)  # atomic write
