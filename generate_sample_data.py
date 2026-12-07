"""Generate a reproducible demo dataset (data/sample_tasks.json)."""
import json
import os
import random
from datetime import datetime, timedelta

random.seed(2601060202)          # roll number as seed -> reproducible
CATS = {
    "study":    ["Revise Python OOP", "Solve DSA problems", "Read DBMS notes", "Finish lab record",
                 "Practice SQL queries", "Prepare for quiz", "Watch ML lecture"],
    "project":  ["Design database schema", "Write unit tests", "Fix login bug", "Update README",
                 "Build dashboard", "Code review", "Deploy prototype"],
    "personal": ["Gym workout", "Grocery shopping", "Call family", "Pay hostel fees", "Laundry"],
    "career":   ["Update resume", "Apply for internship", "LinkedIn post", "Mock interview"],
}
start = datetime(2026, 11, 2, 9, 0)
tasks, tid = [], 1
for day in range(35):                                   # 5 weeks of history
    d = start + timedelta(days=day)
    n = random.randint(2, 5) if d.weekday() < 6 else random.randint(0, 2)
    n = int(n * (0.8 + day / 70))                       # gradual improvement
    for _ in range(n):
        cat = random.choice(list(CATS))
        est = random.choice([15, 20, 30, 45, 60, 90])
        due = d + timedelta(days=random.randint(0, 3))
        done = random.random() < (0.72 + day / 200)
        t = {
            "id": tid, "title": random.choice(CATS[cat]), "category": cat,
            "priority": random.choices(["low", "medium", "high"], [2, 4, 3])[0],
            "status": "completed" if done else "pending",
            "due_date": due.strftime("%Y-%m-%d"),
            "created_at": d.strftime("%Y-%m-%d %H:%M"),
            "completed_at": None, "estimated_minutes": est,
            "actual_minutes": None, "notes": "",
        }
        if done:
            finish = d + timedelta(days=random.choices([0, 1, 2, 4], [6, 3, 1, 1])[0],
                                   hours=random.randint(1, 9))
            finish = min(finish, datetime(2026, 12, 6, 20, 0))
            t["completed_at"] = finish.strftime("%Y-%m-%d %H:%M")
            t["actual_minutes"] = max(5, int(est * random.uniform(0.7, 1.5)))
        tasks.append(t); tid += 1

os.makedirs("data", exist_ok=True)
with open("data/sample_tasks.json", "w") as fh:
    json.dump(tasks, fh, indent=2)
print(f"Generated {len(tasks)} sample tasks -> data/sample_tasks.json")
