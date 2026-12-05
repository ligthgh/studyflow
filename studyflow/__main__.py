"""Command line interface."""

import argparse
import csv
import sys
from pathlib import Path

from studyflow.planner import build_plan, read_capacity, read_tasks
from studyflow.report import save_report
from studyflow.verify import verify


def main():
    parser = argparse.ArgumentParser(description="StudyFlow planner")
    parser.add_argument("command", choices=["plan", "verify"])
    parser.add_argument("--tasks", type=Path, default=Path("data/tasks.csv"))
    parser.add_argument("--capacity", type=Path, default=Path("data/capacity.csv"))
    parser.add_argument("--output", type=Path, default=Path("dist"))
    args = parser.parse_args()
    try:
        if args.command == "plan":
            plan = build_plan(read_tasks(args.tasks), read_capacity(args.capacity))
            save_report(plan, args.tasks, args.capacity, args.output)
            s = plan["summary"]
            print(f"StudyFlow: {s['tasks']} tasks; {s['scheduled']}/{s['required']} minutes; "
                  f"{s['at_risk']} at risk; {s['remaining']} minutes unplanned")
            print(f"Report: {args.output / 'report.html'}")
        else:
            verify(args.tasks, args.capacity, args.output)
            print("Verified: hashes, CSV/JSON consistency, deadlines, capacity, task balances, ordering, HTML")
    except (ValueError, OSError, csv.Error, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
