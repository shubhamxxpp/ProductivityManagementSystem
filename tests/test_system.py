import os
import sys
import tempfile
import unittest
from datetime import date, datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from productivity.analytics import ProductivityAnalyzer      # noqa: E402
from productivity.manager import TaskManager                 # noqa: E402
from productivity.models import Task                         # noqa: E402
from productivity.storage import JSONStorage                 # noqa: E402


class BaseCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "tasks.json")
        self.mgr = TaskManager(JSONStorage(self.path))

    def tearDown(self):
        self.tmp.cleanup()


class TestModel(unittest.TestCase):
    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            Task(id=1, title="   ")

    def test_invalid_priority(self):
        with self.assertRaises(ValueError):
            Task(id=1, title="x", priority="urgent")

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            Task(id=1, title="x", due_date="31-12-2026")

    def test_overdue(self):
        t = Task(id=1, title="x", due_date="2026-01-01")
        self.assertTrue(t.is_overdue(date(2026, 2, 1)))


class TestManager(BaseCase):
    def test_add_and_persist(self):
        self.mgr.add_task("Write report", category="Study")
        reloaded = TaskManager(JSONStorage(self.path))
        self.assertEqual(len(reloaded.tasks), 1)
        self.assertEqual(reloaded.tasks[0].category, "study")

    def test_ids_increment(self):
        a = self.mgr.add_task("A"); b = self.mgr.add_task("B")
        self.assertEqual(b.id, a.id + 1)

    def test_complete_and_double_complete(self):
        t = self.mgr.add_task("A")
        done = self.mgr.complete_task(t.id, actual_minutes=20)
        self.assertEqual(done.status, "completed")
        self.assertEqual(done.actual_minutes, 20)
        with self.assertRaises(ValueError):
            self.mgr.complete_task(t.id)

    def test_delete_and_missing(self):
        t = self.mgr.add_task("A")
        self.mgr.delete_task(t.id)
        with self.assertRaises(KeyError):
            self.mgr.get(t.id)

    def test_filter_search_sort(self):
        self.mgr.add_task("Gym", category="personal", priority="low")
        self.mgr.add_task("Fix bug", category="project", priority="high")
        self.assertEqual(len(self.mgr.filter(category="project")), 1)
        self.assertEqual(self.mgr.search("bug")[0].title, "Fix bug")
        self.assertEqual(self.mgr.sorted_by_priority()[0].priority, "high")


class TestAnalytics(BaseCase):
    def _seed(self):
        self.mgr.add_task("A", due_date="2026-11-10", estimated_minutes=30)
        self.mgr.add_task("B", due_date="2026-11-10", estimated_minutes=60)
        self.mgr.add_task("C", due_date="2026-11-01", estimated_minutes=30)
        self.mgr.complete_task(1, 30, datetime(2026, 11, 9, 10, 0))
        self.mgr.complete_task(2, 60, datetime(2026, 11, 11, 10, 0))   # late

    def test_rates(self):
        self._seed()
        an = ProductivityAnalyzer(self.mgr.tasks, today=date(2026, 11, 20))
        self.assertAlmostEqual(an.completion_rate(), 66.67, places=1)
        self.assertEqual(an.on_time_rate(), 50.0)
        self.assertEqual(an.overdue_count(), 1)
        self.assertEqual(an.estimation_accuracy(), 1.0)

    def test_empty_data_safe(self):
        an = ProductivityAnalyzer([])
        self.assertEqual(an.completion_rate(), 0.0)
        self.assertEqual(an.productivity_score(), 0.0)

    def test_streak(self):
        self._seed()
        an = ProductivityAnalyzer(self.mgr.tasks)
        self.assertEqual(an.current_streak(), 1)


if __name__ == "__main__":
    unittest.main()
