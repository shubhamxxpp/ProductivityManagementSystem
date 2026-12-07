"""Data model for a task."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, date
from typing import Optional

PRIORITIES = ("low", "medium", "high")
STATUSES = ("pending", "in_progress", "completed")
DATE_FMT = "%Y-%m-%d"
DATETIME_FMT = "%Y-%m-%d %H:%M"


@dataclass
class Task:
    id: int
    title: str
    category: str = "general"
    priority: str = "medium"
    status: str = "pending"
    due_date: Optional[str] = None          # YYYY-MM-DD
    created_at: str = ""                    # YYYY-MM-DD HH:MM
    completed_at: Optional[str] = None      # YYYY-MM-DD HH:MM
    estimated_minutes: int = 30
    actual_minutes: Optional[int] = None
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.title or not self.title.strip():
            raise ValueError("Task title cannot be empty.")
        self.title = self.title.strip()
        self.category = (self.category or "general").strip().lower()
        self.priority = self.priority.lower()
        self.status = self.status.lower()
        if self.priority not in PRIORITIES:
            raise ValueError(f"priority must be one of {PRIORITIES}")
        if self.status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")
        if self.due_date:
            datetime.strptime(self.due_date, DATE_FMT)  # validate
        if self.estimated_minutes <= 0:
            raise ValueError("estimated_minutes must be positive")
        if not self.created_at:
            self.created_at = datetime.now().strftime(DATETIME_FMT)

    # ------------------------------------------------------------------ helpers
    @property
    def is_completed(self) -> bool:
        return self.status == "completed"

    def is_overdue(self, today: Optional[date] = None) -> bool:
        if self.is_completed or not self.due_date:
            return False
        today = today or date.today()
        return datetime.strptime(self.due_date, DATE_FMT).date() < today

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(**data)
