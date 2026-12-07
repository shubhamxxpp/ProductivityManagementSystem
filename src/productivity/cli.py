"""Command line interface (argparse sub-commands + interactive menu)."""
from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __author__, __roll_no__
from .analytics import ProductivityAnalyzer
from .manager import TaskManager
from .models import Task
from .storage import JSONStorage
from .visualizer import Visualizer

BANNER = f"""
==============================================
  PRODUCTIVITY MANAGEMENT SYSTEM  (Capstone)
  {__author__} | Roll No: {__roll_no__}
=============================================="""


def print_tasks(tasks: List[Task]) -> None:
    if not tasks:
        print("No tasks found.")
        return
    print(f"{'ID':<4}{'Title':<34}{'Category':<11}{'Prio':<8}{'Status':<13}{'Due':<11}")
    print("-" * 81)
    for t in tasks:
        print(f"{t.id:<4}{t.title[:32]:<34}{t.category[:9]:<11}{t.priority:<8}"
              f"{t.status:<13}{(t.due_date or '-'):<11}")


def print_report(analyzer: ProductivityAnalyzer) -> None:
    print("\n----- PRODUCTIVITY REPORT -----")
    for key, val in analyzer.summary().items():
        print(f"{key.replace('_', ' ').title():<28}: {val}")
    print("\nBy category:\n", analyzer.by_category().to_string())


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="productivity", description="Productivity Management System")
    p.add_argument("--data", default="data/tasks.json", help="path to tasks JSON file")
    sub = p.add_subparsers(dest="command")

    a = sub.add_parser("add", help="add a task")
    a.add_argument("title")
    a.add_argument("-c", "--category", default="general")
    a.add_argument("-p", "--priority", default="medium", choices=["low", "medium", "high"])
    a.add_argument("-d", "--due", default=None, help="YYYY-MM-DD")
    a.add_argument("-e", "--estimate", type=int, default=30, help="estimated minutes")

    l = sub.add_parser("list", help="list tasks")
    l.add_argument("--status"); l.add_argument("--category"); l.add_argument("--priority")

    c = sub.add_parser("complete", help="mark task complete")
    c.add_argument("id", type=int)
    c.add_argument("-m", "--minutes", type=int, default=None, help="actual minutes spent")

    d = sub.add_parser("delete", help="delete a task")
    d.add_argument("id", type=int)

    s = sub.add_parser("search", help="search tasks")
    s.add_argument("keyword")

    sub.add_parser("report", help="print analytics report")
    sub.add_parser("charts", help="generate all charts")
    sub.add_parser("menu", help="interactive menu")
    return p


def interactive_menu(mgr: TaskManager) -> None:
    print(BANNER)
    while True:
        print("\n1.Add  2.List  3.Complete  4.Delete  5.Search  6.Report  7.Charts  0.Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                title = input("Title: ")
                cat = input("Category [general]: ") or "general"
                pr = input("Priority (low/medium/high) [medium]: ") or "medium"
                due = input("Due date YYYY-MM-DD (optional): ") or None
                est = int(input("Estimated minutes [30]: ") or 30)
                t = mgr.add_task(title, category=cat, priority=pr, due_date=due, estimated_minutes=est)
                print(f"Added task #{t.id}")
            elif choice == "2":
                print_tasks(mgr.sorted_by_priority())
            elif choice == "3":
                tid = int(input("Task ID: "))
                mins = input("Actual minutes (optional): ")
                mgr.complete_task(tid, int(mins) if mins else None)
                print("Task completed.")
            elif choice == "4":
                mgr.delete_task(int(input("Task ID: "))); print("Deleted.")
            elif choice == "5":
                print_tasks(mgr.search(input("Keyword: ")))
            elif choice == "6":
                print_report(ProductivityAnalyzer(mgr.tasks))
            elif choice == "7":
                paths = Visualizer(ProductivityAnalyzer(mgr.tasks)).generate_all()
                print("Charts saved:", *paths.values(), sep="\n  ")
            elif choice == "0":
                print("Goodbye!"); return
            else:
                print("Invalid choice.")
        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}")


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    mgr = TaskManager(JSONStorage(args.data))
    try:
        if args.command in (None, "menu"):
            interactive_menu(mgr)
        elif args.command == "add":
            t = mgr.add_task(args.title, category=args.category, priority=args.priority,
                             due_date=args.due, estimated_minutes=args.estimate)
            print(f"Added task #{t.id}: {t.title}")
        elif args.command == "list":
            print_tasks(mgr.sorted_by_priority(mgr.filter(args.status, args.category, args.priority)))
        elif args.command == "complete":
            mgr.complete_task(args.id, args.minutes); print(f"Task {args.id} completed.")
        elif args.command == "delete":
            mgr.delete_task(args.id); print(f"Task {args.id} deleted.")
        elif args.command == "search":
            print_tasks(mgr.search(args.keyword))
        elif args.command == "report":
            print_report(ProductivityAnalyzer(mgr.tasks))
        elif args.command == "charts":
            for name, path in Visualizer(ProductivityAnalyzer(mgr.tasks)).generate_all().items():
                print(f"{name}: {path}")
    except (ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
