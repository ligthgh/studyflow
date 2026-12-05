"""Check downloaded artifacts against inputs without calling the planner."""

import csv
import json
from collections import Counter
from pathlib import Path

from studyflow.planner import read_capacity, read_tasks
from studyflow.report import FILES, digest, render_html


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(tasks_path, capacity_path, directory):
    directory = Path(directory)
    tasks = {t.id: t for t in read_tasks(tasks_path)}
    capacity = {d.isoformat(): n for d, n in read_capacity(capacity_path).items()}
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    require(manifest["project"] == "StudyFlow", "Wrong project")
    require(manifest["inputs"] == {"tasks": digest(tasks_path), "capacity": digest(capacity_path)},
            "Input hash mismatch")
    require(manifest["files"] == {name: digest(directory / name) for name in FILES},
            "Output hash mismatch")
    plan = json.loads((directory / "plan.json").read_text(encoding="utf-8"))
    with (directory / "schedule.csv").open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        require(reader.fieldnames == ["date", "task_id", "minutes"], "Invalid CSV header")
        rows = []
        for r in reader:
            require(None not in r and all(v is not None and v.strip() for v in r.values()),
                    f"Invalid CSV row at line {reader.line_num}")
            rows.append({"date": r["date"], "task_id": r["task_id"], "minutes": int(r["minutes"])})
    require(rows == plan["allocations"], "CSV differs from JSON")
    used, assigned = Counter(), Counter()
    # Verify the greedy rule independently: at each allocation, choose the
    # earliest eligible deadline, then greatest priority and lowest ID.
    cursor = 0
    for day, limit in sorted(capacity.items()):
        while cursor < len(rows) and rows[cursor]["date"] == day:
            row = rows[cursor]
            key, minutes = row["task_id"], row["minutes"]
            require(key in tasks and minutes > 0, f"Invalid allocation: {row}")
            eligible = [t for t in tasks.values() if t.deadline.isoformat() >= day
                        and assigned[t.id] < t.minutes]
            require(bool(eligible), f"No eligible tasks on {day}")
            first = min(eligible, key=lambda t: (t.deadline, -t.priority, t.id))
            require(key == first.id, f"Incorrect task order/deadline on {day}: {key}")
            require(minutes == min(limit - used[day], first.minutes - assigned[key]),
                    f"Incorrect allocation size on {day}: {key}")
            used[day] += minutes
            assigned[key] += minutes
            cursor += 1
        require(used[day] <= limit, f"Capacity exceeded on {day}")
        require(used[day] == limit or not any(t.deadline.isoformat() >= day and
                assigned[t.id] < t.minutes for t in tasks.values()), f"Unused eligible time on {day}")
    require(cursor == len(rows), "Unknown date or incorrect chronological order")
    expected_tasks = []
    for t in sorted(tasks.values(), key=lambda t: (t.deadline, -t.priority, t.id)):
        left = t.minutes - assigned[t.id]
        expected_tasks.append({"id": t.id, "title": t.title, "deadline": t.deadline.isoformat(),
                               "priority": t.priority, "required": t.minutes,
                               "scheduled": assigned[t.id], "remaining": left,
                               "status": "at_risk" if left else "planned"})
    require(plan["tasks"] == expected_tasks, "Task balances/statuses mismatch")
    require(plan["days"] == [{"date": d, "capacity": n, "used": used[d], "free": n - used[d]}
                             for d, n in sorted(capacity.items())], "Daily balances mismatch")
    required, scheduled, total = sum(t.minutes for t in tasks.values()), sum(assigned.values()), sum(capacity.values())
    require(plan["summary"] == {"tasks": len(tasks), "at_risk": sum(t["remaining"] > 0 for t in expected_tasks),
                                "required": required, "scheduled": scheduled, "remaining": required - scheduled,
                                "capacity": total, "free": total - scheduled}, "Summary mismatch")
    require((directory / "report.html").read_text(encoding="utf-8") == render_html(plan),
            "HTML does not correspond to the plan")
