# Productivity Management System

**Capstone Project** | Python-based productivity management system that helps users manage tasks,
analyze productivity trends and generate visual insights.

| | |
|---|---|
| **Name** | Shubham Yadav |
| **Roll No.** | 2601060202 |
| **Language** | Python 3.9+ |
| **Libraries** | pandas, matplotlib (standard library for everything else) |

## Features
- **Task management** – add, update, complete, delete, search, filter and priority-sort tasks (JSON persistence).
- **Analytics** – completion rate, on-time rate, overdue tasks, estimation accuracy, streaks, weekly trend direction and a weighted productivity score.
- **Visual insights** – 6 auto-generated charts (daily trend, weekly trend, category, priority, weekday, estimated vs actual).
- **Two interfaces** – argparse sub-commands and an interactive menu.
- **Tested** – 12 unit tests (`unittest`).

## Project Structure
```
productivity-management-system/
├── main.py                    # entry point
├── generate_sample_data.py    # reproducible demo dataset
├── requirements.txt
├── src/productivity/
│   ├── models.py              # Task dataclass + validation
│   ├── storage.py             # JSON persistence (atomic writes)
│   ├── manager.py             # CRUD, search, filter, sort
│   ├── analytics.py           # pandas based metrics
│   ├── visualizer.py          # matplotlib charts
│   └── cli.py                 # command line / menu
├── tests/test_system.py
├── data/sample_tasks.json     # 90 demo tasks (5 weeks)
├── outputs/charts/            # generated charts
└── docs/Productivity_Management_System_Final_Report.pdf
```

## Installation
```bash
git clone <your-repo-url>
cd productivity-management-system
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage
```bash
python main.py menu                                   # interactive menu
python main.py add "Finish capstone" -c study -p high -d 2026-12-10 -e 90
python main.py list --status pending
python main.py complete 1 -m 80                       # finished in 80 minutes
python main.py search capstone

# Try the demo dataset
python main.py --data data/sample_tasks.json report
python main.py --data data/sample_tasks.json charts   # saves PNGs to outputs/charts/
```

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Productivity Score
`score = 0.5 × completion rate + 0.3 × on-time rate + 0.2 × estimation score`
(estimation score = `100 − |1 − actual/estimated| × 100`, floored at 0).

## Author
Shubham Yadav – Roll No. 2601060202
