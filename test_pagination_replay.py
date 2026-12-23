"""Check the newcomer-facing offline replay from the repository root."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


class PaginationReplayTests(unittest.TestCase):
    def test_replay_comparison(self):
        command = [sys.executable, "examples/pagination-progress/replay.py"]
        output = subprocess.check_output(command, cwd=Path(__file__).resolve().parent,
                                         text=True)
        cases = {row["case"]: row for row in map(json.loads, output.splitlines())}
        self.assertEqual(set(cases), {"normal", "duplicate_page", "empty_page", "total_changed"})
        expected = {
            "normal": ([0, 2, 4], "reported_total_reached", [0, 2, 4], "end_candidate", "reported_total_reached"),
            "duplicate_page": ([0, 2, 4], "reported_total_reached", [0, 2], "coverage_unknown", "duplicate_id"),
            "empty_page": ([0, 2, 2], "page_budget_exhausted", [0, 2], "coverage_unknown", "no_progress"),
            "total_changed": ([0, 2, 4], "reported_total_reached", [0, 2], "coverage_unknown", "total_changed"),
        }
        for name, (cap_offsets, cap_status, guard_offsets, guard_state, guard_reason) in expected.items():
            with self.subTest(name=name):
                case = cases[name]
                self.assertEqual(case["cap_only"], {"offsets": cap_offsets, "state": cap_status})
                self.assertEqual(case["guard"], {"offsets": guard_offsets, "state": guard_state,
                                                  "reason": guard_reason})


if __name__ == "__main__":
    unittest.main()
