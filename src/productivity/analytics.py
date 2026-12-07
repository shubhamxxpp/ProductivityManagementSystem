"""Productivity analytics built on pandas."""
from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

import pandas as pd

from .models import Task


def to_dataframe(tasks: List[Task]) -> pd.DataFrame:
    """Convert tasks to a DataFrame with parsed date columns."""
    cols = list(Task.__dataclass_fields__.keys())
    df = pd.DataFrame([t.to_dict() for t in tasks], columns=cols)
    for col in ("created_at", "completed_at"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["due_date"] = pd.to_datetime(df["due_date"], errors="coerce")
    return df


class ProductivityAnalyzer:
    def __init__(self, tasks: List[Task], today: Optional[date] = None) -> None:
        self.tasks = tasks
        self.today = today or date.today()
        self.df = to_dataframe(tasks)

    # ------------------------------------------------------------- core metrics
    def completion_rate(self) -> float:
        if self.df.empty:
            return 0.0
        return round(100 * (self.df["status"] == "completed").mean(), 2)

    def overdue_count(self) -> int:
        return sum(1 for t in self.tasks if t.is_overdue(self.today))

    def on_time_rate(self) -> float:
        done = self.df[(self.df["status"] == "completed") & self.df["due_date"].notna()]
        if done.empty:
            return 0.0
        on_time = (done["completed_at"].dt.normalize() <= done["due_date"]).mean()
        return round(100 * on_time, 2)

    def estimation_accuracy(self) -> float:
        """Average (actual / estimated) ratio; 1.0 means perfect estimation."""
        done = self.df[(self.df["status"] == "completed") & self.df["actual_minutes"].notna()]
        if done.empty:
            return 0.0
        return round((done["actual_minutes"] / done["estimated_minutes"]).mean(), 2)

    def total_time_spent(self) -> int:
        return int(self.df["actual_minutes"].fillna(0).sum()) if not self.df.empty else 0

    def by_category(self) -> pd.DataFrame:
        if self.df.empty:
            return pd.DataFrame(columns=["total", "completed", "rate"])
        out = pd.DataFrame({
            "total": self.df.groupby("category").size(),
            "completed": self.df[self.df["status"] == "completed"].groupby("category").size(),
        }).fillna(0).astype(int)
        out["rate"] = (100 * out["completed"] / out["total"]).round(1)
        return out.sort_values("completed", ascending=False)

    def by_priority(self) -> pd.Series:
        return self.df["priority"].value_counts().reindex(["high", "medium", "low"]).fillna(0).astype(int)

    # -------------------------------------------------------------- time series
    def daily_completed(self) -> pd.Series:
        done = self.df[self.df["status"] == "completed"].copy()
        if done.empty:
            return pd.Series(dtype=int)
        s = done.groupby(done["completed_at"].dt.normalize()).size()
        full = pd.date_range(s.index.min(), s.index.max(), freq="D")
        return s.reindex(full, fill_value=0)

    def weekly_completed(self) -> pd.Series:
        daily = self.daily_completed()
        return daily.resample("W").sum() if not daily.empty else daily

    def weekday_distribution(self) -> pd.Series:
        done = self.df[self.df["status"] == "completed"]
        names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        if done.empty:
            return pd.Series(0, index=names)
        counts = done["completed_at"].dt.dayofweek.value_counts().reindex(range(7), fill_value=0)
        counts.index = names
        return counts

    def rolling_average(self, window: int = 7) -> pd.Series:
        return self.daily_completed().rolling(window, min_periods=1).mean().round(2)

    def current_streak(self) -> int:
        """Consecutive days (ending at the latest active day) with >=1 completion."""
        daily = self.daily_completed()
        streak = 0
        for value in reversed(daily.tolist()):
            if value > 0:
                streak += 1
            else:
                break
        return streak

    def trend_direction(self) -> str:
        weekly = self.weekly_completed()
        if len(weekly) < 2:
            return "insufficient data"
        half = len(weekly) // 2
        first, second = weekly.iloc[:half].mean(), weekly.iloc[half:].mean()
        if second > first * 1.05:
            return "improving"
        if second < first * 0.95:
            return "declining"
        return "stable"

    # ------------------------------------------------------------------- score
    def productivity_score(self) -> float:
        """Weighted 0-100 score: completion 50%, on-time 30%, estimation 20%."""
        if self.df.empty:
            return 0.0
        est = self.estimation_accuracy()
        est_score = max(0.0, 100 - abs(1 - est) * 100) if est else 0.0
        score = 0.5 * self.completion_rate() + 0.3 * self.on_time_rate() + 0.2 * est_score
        return round(score, 1)

    def summary(self) -> Dict[str, object]:
        return {
            "total_tasks": len(self.df),
            "completed": int((self.df["status"] == "completed").sum()) if not self.df.empty else 0,
            "completion_rate_pct": self.completion_rate(),
            "on_time_rate_pct": self.on_time_rate(),
            "overdue_tasks": self.overdue_count(),
            "total_time_spent_min": self.total_time_spent(),
            "estimation_ratio": self.estimation_accuracy(),
            "current_streak_days": self.current_streak(),
            "trend": self.trend_direction(),
            "productivity_score": self.productivity_score(),
        }
