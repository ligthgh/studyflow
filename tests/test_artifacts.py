import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from studyflow.planner import build_plan, read_capacity, read_tasks
from studyflow.report import digest, save_report, write_json
from studyflow.verify import verify


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.tasks = self.root / "tasks.csv"
        self.capacity = self.root / "capacity.csv"
        self.output = self.root / "dist"
        self.tasks.write_text("id,title,deadline,minutes,priority\n"
                              "a,<script>alert(1)</script>,2027-01-10,90,3\n"
                              "b,Math,2027-01-11,20,1\n", encoding="utf-8")
        self.capacity.write_text("date,minutes\n2027-01-10,60\n2027-01-11,60\n", encoding="utf-8")
        self.plan = build_plan(read_tasks(self.tasks), read_capacity(self.capacity))
        save_report(self.plan, self.tasks, self.capacity, self.output)

    def check(self):
        verify(self.tasks, self.capacity, self.output)

    def refresh_hash(self, filename):
        path = self.output / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["files"][filename] = digest(self.output / filename)
        write_json(path, manifest)

    def test_valid_report_and_html_escaping(self):
        self.check()
        html = (self.output / "report.html").read_text(encoding="utf-8")
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)

    def test_tampered_output_rejected(self):
        (self.output / "schedule.csv").write_text("bad", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Output hash mismatch"):
            self.check()

    def test_changed_input_rejected(self):
        self.capacity.write_text("date,minutes\n2027-01-10,61\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Input hash mismatch"):
            self.check()

    def test_overallocation_rejected_even_with_fresh_hashes(self):
        self.plan["allocations"][0]["minutes"] = 61
        save_report(self.plan, self.tasks, self.capacity, self.output)
        with self.assertRaisesRegex(ValueError, "Incorrect allocation size"):
            self.check()

    def test_deadline_violation_rejected_even_with_fresh_hashes(self):
        self.plan["allocations"][1]["task_id"] = "a"
        save_report(self.plan, self.tasks, self.capacity, self.output)
        with self.assertRaisesRegex(ValueError, "Incorrect task order/deadline"):
            self.check()

    def test_wrong_summary_rejected_even_with_fresh_hashes(self):
        self.plan["summary"]["remaining"] = 0
        save_report(self.plan, self.tasks, self.capacity, self.output)
        with self.assertRaisesRegex(ValueError, "Summary mismatch"):
            self.check()

    def test_missing_work_rejected(self):
        self.plan["allocations"].pop(0)
        save_report(self.plan, self.tasks, self.capacity, self.output)
        with self.assertRaisesRegex(ValueError, "Unused eligible time"):
            self.check()

    def test_csv_json_disagreement(self):
        (self.output / "schedule.csv").write_text("date,task_id,minutes\n", encoding="utf-8")
        self.refresh_hash("schedule.csv")
        with self.assertRaisesRegex(ValueError, "CSV differs from JSON"):
            self.check()

    def test_extra_csv_field_rejected(self):
        path = self.output / "schedule.csv"
        text = path.read_text(encoding="utf-8").splitlines()
        text[1] += ",unexpected"
        path.write_text("\n".join(text) + "\n", encoding="utf-8")
        self.refresh_hash("schedule.csv")
        with self.assertRaisesRegex(ValueError, "Invalid CSV row"):
            self.check()

    def test_html_disagreement(self):
        (self.output / "report.html").write_text("<html>wrong</html>", encoding="utf-8")
        self.refresh_hash("report.html")
        with self.assertRaisesRegex(ValueError, "HTML does not correspond"):
            self.check()

    def test_zero_capacity_artifact(self):
        self.capacity.write_text("date,minutes\n2027-01-10,0\n", encoding="utf-8")
        plan = build_plan(read_tasks(self.tasks), read_capacity(self.capacity))
        save_report(plan, self.tasks, self.capacity, self.output)
        self.check()

    def test_cli_invalid_input_fails(self):
        self.tasks.write_text("invalid", encoding="utf-8")
        result = subprocess.run([sys.executable, "-m", "studyflow", "plan", "--tasks",
                                 str(self.tasks), "--capacity", str(self.capacity), "--output",
                                 str(self.output)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ERROR:", result.stderr)
