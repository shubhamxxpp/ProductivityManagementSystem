"""Task management logic (CRUD, search, filtering)."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from .models import Task, DATETIME_FMT
from .storage import JSONStorage


class TaskManager:
    def __init__(self, storage: Optional[JSONStorage] = None) -> None:
        self.storage = storage or JSONStorage()
        self.tasks: List[Task] = self.storage.load()

    # ---------------------------------------------------------------- internals
    def _next_id(self) -> int:
        return max((t.id for t in self.tasks), default=0) + 1

    def _save(self) -> None:
        self.storage.save(self.tasks)

    def get(self, task_id: int) -> Task:
        for t in self.tasks:
            if t.id == task_id:
                return t
        raise KeyError(f"Task {task_id} not found")

    # --------------------------------------------------------------------- CRUD
    def add_task(self, title: str, **kwargs) -> Task:
        task = Task(id=self._next_id(), title=title, **kwargs)
        self.tasks.append(task)
        self._save()
        return task

    def update_task(self, task_id: int, **changes) -> Task:
        task = self.get(task_id)
        data = task.to_dict()
        data.update({k: v for k, v in changes.items() if v is not None})
        updated = Task.from_dict(data)           # re-validates
        self.tasks[self.tasks.index(task)] = updated
        self._save()
        return updated

    def complete_task(self, task_id: int, actual_minutes: Optional[int] = None,
                      when: Optional[datetime] = None) -> Task:
        task = self.get(task_id)
        if task.is_completed:
            raise ValueError(f"Task {task_id} is already completed")
        when = when or datetime.now()
        return self.update_task(
            task_id,
            status="completed",
            completed_at=when.strftime(DATETIME_FMT),
            actual_minutes=actual_minutes if actual_minutes else task.estimated_minutes,
        )

    def delete_task(self, task_id: int) -> None:
        task = self.get(task_id)
        self.tasks.remove(task)
        self._save()

    # ------------------------------------------------------------ query helpers
    def filter(self, status: Optional[str] = None, category: Optional[str] = None,
               priority: Optional[str] = None) -> List[Task]:
        result = self.tasks
        if status:
            result = [t for t in result if t.status == status.lower()]
        if category:
            result = [t for t in result if t.category == category.lower()]
        if priority:
            result = [t for t in result if t.priority == priority.lower()]
        return list(result)

    def search(self, keyword: str) -> List[Task]:
        kw = keyword.lower()
        return [t for t in self.tasks if kw in t.title.lower() or kw in t.notes.lower()]

    def sorted_by_priority(self, tasks: Optional[List[Task]] = None) -> List[Task]:
        order = {"high": 0, "medium": 1, "low": 2}
        tasks = self.tasks if tasks is None else tasks
        return sorted(tasks, key=lambda t: (order[t.priority], t.due_date or "9999-12-31"))
