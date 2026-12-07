"""Chart generation with matplotlib (headless friendly)."""
from __future__ import annotations

import os
from typing import Dict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .analytics import ProductivityAnalyzer

PALETTE = ["#2563eb", "#16a34a", "#f59e0b", "#dc2626", "#7c3aed", "#0891b2"]


def _finish(fig, path: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


class Visualizer:
    def __init__(self, analyzer: ProductivityAnalyzer, out_dir: str = "outputs/charts") -> None:
        self.a = analyzer
        self.out = out_dir

    def daily_trend(self) -> str:
        daily, roll = self.a.daily_completed(), self.a.rolling_average(7)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(daily.index, daily.values, color="#93c5fd", label="Completed per day")
        ax.plot(roll.index, roll.values, color="#1d4ed8", lw=2.2, label="7-day average")
        ax.set(title="Daily Task Completion Trend", xlabel="Date", ylabel="Tasks completed")
        ax.legend(); ax.grid(alpha=.3)
        fig.autofmt_xdate()
        return _finish(fig, os.path.join(self.out, "daily_trend.png"))

    def category_bar(self) -> str:
        cat = self.a.by_category()
        fig, ax = plt.subplots(figsize=(8, 4))
        x = range(len(cat))
        ax.bar([i - .2 for i in x], cat["total"], .4, label="Total", color="#cbd5e1")
        ax.bar([i + .2 for i in x], cat["completed"], .4, label="Completed", color="#2563eb")
        ax.set_xticks(list(x)); ax.set_xticklabels(cat.index.str.title())
        ax.set(title="Tasks by Category", ylabel="Number of tasks")
        ax.legend(); ax.grid(axis="y", alpha=.3)
        return _finish(fig, os.path.join(self.out, "category_bar.png"))

    def priority_pie(self) -> str:
        pr = self.a.by_priority()
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.pie(pr.values, labels=[p.title() for p in pr.index], autopct="%1.0f%%",
               colors=["#dc2626", "#f59e0b", "#16a34a"], startangle=90)
        ax.set_title("Priority Distribution")
        return _finish(fig, os.path.join(self.out, "priority_pie.png"))

    def weekday_bar(self) -> str:
        wd = self.a.weekday_distribution()
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(wd.index, wd.values, color=PALETTE[0])
        ax.set(title="Most Productive Weekdays", ylabel="Tasks completed")
        ax.grid(axis="y", alpha=.3)
        return _finish(fig, os.path.join(self.out, "weekday_bar.png"))

    def estimate_vs_actual(self) -> str:
        d = self.a.df
        d = d[(d["status"] == "completed") & d["actual_minutes"].notna()]
        fig, ax = plt.subplots(figsize=(5.5, 5))
        ax.scatter(d["estimated_minutes"], d["actual_minutes"], c="#7c3aed", alpha=.7)
        lim = max(d["estimated_minutes"].max(), d["actual_minutes"].max()) + 10
        ax.plot([0, lim], [0, lim], "--", color="gray", label="Perfect estimate")
        ax.set(title="Estimated vs Actual Time", xlabel="Estimated (min)", ylabel="Actual (min)")
        ax.legend(); ax.grid(alpha=.3)
        return _finish(fig, os.path.join(self.out, "estimate_vs_actual.png"))

    def weekly_trend(self) -> str:
        w = self.a.weekly_completed()
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(range(len(w)), w.values, marker="o", color="#16a34a", lw=2.2)
        ax.set_xticks(range(len(w)))
        ax.set_xticklabels([d.strftime("%d %b") for d in w.index], rotation=30)
        ax.set(title="Weekly Productivity Trend", ylabel="Tasks completed")
        ax.grid(alpha=.3)
        return _finish(fig, os.path.join(self.out, "weekly_trend.png"))

    def generate_all(self) -> Dict[str, str]:
        return {
            "daily_trend": self.daily_trend(),
            "weekly_trend": self.weekly_trend(),
            "category_bar": self.category_bar(),
            "priority_pie": self.priority_pie(),
            "weekday_bar": self.weekday_bar(),
            "estimate_vs_actual": self.estimate_vs_actual(),
        }
