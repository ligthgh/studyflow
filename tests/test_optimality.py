"""Independent exhaustive oracle for the maximum number of planned minutes."""

import unittest
from datetime import date
from itertools import product

from studyflow.planner import Task, build_plan


def exhaustive_maximum(tasks, capacity):
    """Enumerate all attainable task balances, one minute at a time.

    This is deliberately not EDF: each available minute may go to any
    eligible task or stay unused. Only practical for tiny test inputs.
    """
    states = {(0,) * len(tasks)}
    for day, limit in sorted(capacity.items()):
        for _ in range(limit):
            next_states = set(states)
            for state in states:
                for i, task in enumerate(tasks):
                    if day <= task.deadline and state[i] < task.minutes:
                        new = list(state)
                        new[i] += 1
                        next_states.add(tuple(new))
            states = next_states
    return max(map(sum, states))


class OptimalityTests(unittest.TestCase):
    def test_edf_matches_exhaustive_oracle(self):
        days = [date(2027, 1, n) for n in (10, 11, 12)]
        count = 0
        for da, db, ma, mb, c1, c2, c3 in product(
            range(3), range(3), range(1, 4), range(1, 4),
            range(3), range(3), range(3)
        ):
            tasks = [Task("a", "A", days[da], ma, 1),
                     Task("b", "B", days[db], mb, 3)]
            capacity = dict(zip(days, (c1, c2, c3)))
            with self.subTest(deadlines=(da, db), minutes=(ma, mb),
                              capacity=(c1, c2, c3)):
                self.assertEqual(build_plan(tasks, capacity)["summary"]["scheduled"],
                                 exhaustive_maximum(tasks, capacity))
            count += 1
        self.assertEqual(count, 2187)
        print(f"\nExhaustive optimality oracle: {count} small scheduling scenarios checked")
