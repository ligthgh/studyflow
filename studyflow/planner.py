"""Input validation and earliest-deadline-first scheduling."""

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    deadline: date
    minutes: int
    priority: int


def read_rows(path, fields):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != fields:
            raise ValueError(f"{path}: expected columns {fields}")
        rows = []
        for row in reader:
            if None in row or any(v is None or not v.strip() for v in row.values()):
                raise ValueError(f"{path}, line {reader.line_num}: missing/extra value")
            rows.append({k: v.strip() for k, v in row.items()})
        if not rows:
            raise ValueError(f"{path}: no data rows")
        return rows


def parse_date(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError(f"Expected YYYY-MM-DD: {value}")
    return parsed


def read_tasks(path):
    tasks = []
    ids = set()
    for row in read_rows(path, ["id", "title", "deadline", "minutes", "priority"]):
        task = Task(row["id"], row["title"], parse_date(row["deadline"]),
                    int(row["minutes"]), int(row["priority"]))
        if task.id in ids:
            raise ValueError(f"Duplicate task ID: {task.id}")
        if task.minutes <= 0 or not 1 <= task.priority <= 3:
            raise ValueError(f"Task {task.id}: minutes > 0 and priority 1..3 required")
        ids.add(task.id)
        tasks.append(task)
    return tasks


def read_capacity(path):
    capacity = {}
    for row in read_rows(path, ["date", "minutes"]):
        day = parse_date(row["date"])
        minutes = int(row["minutes"])
        if day in capacity or not 0 <= minutes <= 1440:
            raise ValueError(f"Day {day}: duplicate date or minutes outside 0..1440")
        capacity[day] = minutes
    return capacity


def build_plan(tasks, capacity):
    """Split tasks by minutes; never allocate time after a deadline."""
    order = sorted(tasks, key=lambda t: (t.deadline, -t.priority, t.id))
    remaining = {t.id: t.minutes for t in order}
    allocations = []
    daily = []
    for day, available in sorted(capacity.items()):
        free = available
        for task in order:
            if free == 0:
                break
            if day > task.deadline or remaining[task.id] == 0:
                continue
            minutes = min(free, remaining[task.id])
            allocations.append({"date": day.isoformat(), "task_id": task.id,
                                "minutes": minutes})
            remaining[task.id] -= minutes
            free -= minutes
        daily.append({"date": day.isoformat(), "capacity": available,
                      "used": available - free, "free": free})
    statuses = []
    for task in order:
        left = remaining[task.id]
        statuses.append({"id": task.id, "title": task.title,
                         "deadline": task.deadline.isoformat(), "priority": task.priority,
                         "required": task.minutes, "scheduled": task.minutes - left,
                         "remaining": left, "status": "at_risk" if left else "planned"})
    required = sum(t.minutes for t in tasks)
    total_capacity = sum(capacity.values())
    scheduled = sum(a["minutes"] for a in allocations)
    return {"summary": {"tasks": len(tasks), "at_risk": sum(t["remaining"] > 0 for t in statuses),
                        "required": required, "scheduled": scheduled,
                        "remaining": required - scheduled, "capacity": total_capacity,
                        "free": total_capacity - scheduled},
            "tasks": statuses, "days": daily, "allocations": allocations}
