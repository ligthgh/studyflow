import tempfile
import unittest
from datetime import date
from pathlib import Path

from studyflow.planner import Task, build_plan, read_capacity, read_tasks


D1, D2, D3 = (date(2027, 1, n) for n in (10, 11, 12))


class PlannerTests(unittest.TestCase):
    def test_deadline_precedes_priority(self):
        tasks = [Task("late", "Later", D2, 60, 3), Task("soon", "Soon", D1, 60, 1)]
        plan = build_plan(tasks, {D1: 60, D2: 60})
        self.assertEqual([a["task_id"] for a in plan["allocations"]], ["soon", "late"])
        self.assertEqual(plan["summary"]["at_risk"], 0)

    def test_priority_and_id_break_ties(self):
        tasks = [Task("z", "Z", D1, 10, 3), Task("b", "B", D1, 10, 1),
                 Task("a", "A", D1, 10, 3)]
        plan = build_plan(tasks, {D1: 20})
        self.assertEqual([a["task_id"] for a in plan["allocations"]], ["a", "z"])
        self.assertEqual(plan["tasks"][-1]["remaining"], 10)

    def test_task_split_across_days(self):
        plan = build_plan([Task("a", "A", D2, 90, 2)], {D2: 60, D1: 40})
        self.assertEqual([a["minutes"] for a in plan["allocations"]], [40, 50])
        self.assertEqual(plan["days"][1]["free"], 10)

    def test_no_allocations_after_deadline(self):
        plan = build_plan([Task("a", "A", D1, 100, 2)], {D1: 30, D2: 500})
        self.assertEqual(plan["summary"]["remaining"], 70)
        self.assertEqual(plan["summary"]["free"], 500)
        self.assertEqual(plan["tasks"][0]["status"], "at_risk")
        self.assertEqual(len(plan["allocations"]), 1)

    def test_zero_capacity(self):
        plan = build_plan([Task("a", "A", D1, 10, 1)], {D1: 0})
        self.assertEqual(plan["allocations"], [])
        self.assertEqual(plan["summary"]["at_risk"], 1)

    def test_deterministic_for_permuted_inputs(self):
        tasks = [Task("b", "B", D2, 35, 1), Task("a", "A", D2, 30, 2)]
        self.assertEqual(build_plan(tasks, {D1: 20, D2: 30}),
                         build_plan(tasks[::-1], {D2: 30, D1: 20}))

    def test_exact_capacity_and_deadline_inclusive(self):
        plan = build_plan([Task("a", "A", D2, 60, 1)], {D2: 60, D3: 0})
        self.assertEqual(plan["summary"]["free"], 0)
        self.assertEqual(plan["tasks"][0]["status"], "planned")


class InputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "input.csv"

    def write(self, text):
        self.path.write_text(text, encoding="utf-8")
        return self.path

    def test_invalid_tasks(self):
        header = "id,title,deadline,minutes,priority\n"
        cases = ["", "a,A,2027-01-10,0,1\n", "a,A,2027-01-10,10,4\n",
                 "a,A,2027-02-30,10,1\n", "a,A,20270110,10,1\n",
                 "a,A,2027-01-10,ten,1\n", "a,,2027-01-10,10,1\n",
                 "a,A,2027-01-10,10,1,extra\n", "a,A,2027-01-10,10\n",
                 "a,A,2027-01-10,10,1\na,B,2027-01-11,20,2\n"]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                read_tasks(self.write(header + case))

    def test_invalid_capacity(self):
        for case in ["", "2027-01-10,-1\n", "2027-01-10,1441\n",
                     "2027-01-10,1\n2027-01-10,2\n"]:
            with self.subTest(case=case), self.assertRaises(ValueError):
                read_capacity(self.write("date,minutes\n" + case))

    def test_wrong_header(self):
        with self.assertRaisesRegex(ValueError, "expected columns"):
            read_tasks(self.write("wrong,header\na,b\n"))

    def test_valid_inputs(self):
        task = read_tasks(self.write("id,title,deadline,minutes,priority\na, A ,2027-01-10,1,3\n"))
        self.assertEqual(task, [Task("a", "A", D1, 1, 3)])
        self.assertEqual(read_capacity(self.write("date,minutes\n2027-01-10,0\n")), {D1: 0})
