import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from offset_coverage import evaluate_offset_trace


def page(offset, rows, total=3, group="G1", snapshot="S1"):
    return dict(offset=offset, total=total, group=group, snapshot=snapshot, rows=rows)


def trace(pages=None, ids=None, budget=3):
    return dict(id="trace", roster=dict(group="G1", snapshot="S1",
                ids=["A","B","C"] if ids is None else ids),
                max_pages=budget, pages=[
                    page(0, [["A","done"],["B","done"]], "3"),
                    page(2, [["C","done"]]),
                ] if pages is None else pages)


class OffsetCoverageTests(unittest.TestCase):
    def check(self, t, decision, reason, progress, checked):
        r = evaluate_offset_trace(t)
        self.assertEqual((r["decision"],r["reason"],r["progress_state"],r["pages_checked"]),
                         (decision,reason,progress,checked))
        self.assertEqual(r["id"],"trace")

    def test_only_exact_done_roster_can_close(self):
        self.check(trace(), "close","all_expected_children_done","end_candidate",2)

    def test_equal_total_wrong_members_does_not_close(self):
        t=trace([page(0,[["A","done"],["B","done"]]),page(2,[["X","done"]])])
        self.check(t,"coverage_unknown","roster_mismatch","end_candidate",2)

    def test_reported_total_smaller_than_roster_is_not_coverage(self):
        t=trace([page(0,[["A","done"],["B","done"]],2)])
        self.check(t,"coverage_unknown","roster_mismatch","end_candidate",1)

    def test_reported_empty_with_nonempty_roster_is_not_coverage(self):
        self.check(trace([page(0,[],0)]),"coverage_unknown","roster_mismatch","end_candidate",1)

    def test_exact_budget_can_finish(self):
        self.check(trace(budget=2),"close","all_expected_children_done","end_candidate",2)

    def test_open_child_stays_open_after_complete_read(self):
        t=trace([page(0,[["A","done"],["B","done"]]),page(2,[["C","open"]])])
        self.check(t,"keep_open","confirmed_open_child","end_candidate",2)

    def test_duplicate_second_page_stops_before_later_page(self):
        t=trace([page(0,[["A","done"]]),page(1,[["A","done"]]),page(2,[["C","done"]])])
        self.check(t,"coverage_unknown","duplicate_id","coverage_unknown",2)

    def test_wrong_offset_cannot_be_fabricated(self):
        t=trace([page(0,[["A","done"]]),page(2,[["B","done"],["C","done"]])])
        self.check(t,"coverage_unknown","invalid_offset","coverage_unknown",2)

    def test_total_drift_rejected_even_if_final_roster_matches(self):
        t=trace([page(0,[["A","done"]],4),page(1,[["B","done"],["C","done"]],3)])
        self.check(t,"coverage_unknown","total_changed","coverage_unknown",2)

    def test_snapshot_drift_rejected_even_when_ids_match(self):
        t=trace([page(0,[["A","done"]]),page(1,[["B","done"],["C","done"]],snapshot="S2")])
        self.check(t,"coverage_unknown","group_or_snapshot_mismatch","coverage_unknown",2)

    def test_foreign_group_rejected(self):
        t=trace([page(0,[["A","done"]],group="foreign")])
        self.check(t,"coverage_unknown","group_or_snapshot_mismatch","coverage_unknown",1)

    def test_no_progress_rejected(self):
        t=trace([page(0,[["A","done"]]),page(1,[])])
        self.check(t,"coverage_unknown","no_progress","coverage_unknown",2)

    def test_truncated_trace_not_complete(self):
        t=trace([page(0,[["A","done"]])])
        self.check(t,"coverage_unknown","missing_page","continue",1)

    def test_no_pages_is_unknown(self):
        self.check(trace([]),"coverage_unknown","missing_page","not_started",0)

    def test_budget_does_not_allow_extra_read(self):
        self.check(trace(budget=1),"coverage_unknown","page_budget_exhausted","coverage_unknown",1)

    def test_extra_page_after_end_not_silently_ignored(self):
        t=trace([page(0,[["A","done"],["B","done"],["C","done"]]),page(3,[])])
        self.check(t,"coverage_unknown","extra_page_after_end","end_candidate",1)

    def test_no_independent_roster_never_closes(self):
        t=trace()
        t["roster"]=None
        self.check(t,"coverage_unknown","no_authoritative_roster","not_started",0)

    def test_reported_zero_is_not_evidence_to_close_empty_roster(self):
        t=trace([page(0,[],0)],ids=[])
        self.check(t,"coverage_unknown","empty_or_duplicate_roster","not_started",0)

    def test_bad_row_status_rejected(self):
        t=trace([page(0,[["A","unknown"]])])
        self.check(t,"coverage_unknown","invalid_page_rows","coverage_unknown",1)

    def test_invalid_budget_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_offset_trace(trace(budget=True))

    def test_no_mutation(self):
        t=trace()
        before=copy.deepcopy(t)
        evaluate_offset_trace(t)
        self.assertEqual(t,before)

    def test_demonstration_cli(self):
        run=subprocess.check_output([sys.executable,"examples/offset-to-closure/replay.py"],
            cwd=Path(__file__).resolve().parent,text=True)
        rows=[json.loads(line) for line in run.splitlines()]
        self.assertEqual([(r["id"],r["decision"],r["reason"],r["progress_state"]) for r in rows],[
            ("exact-done","close","all_expected_children_done","end_candidate"),
            ("wrong-id","coverage_unknown","roster_mismatch","end_candidate"),
            ("open-child","keep_open","confirmed_open_child","end_candidate"),
            ("duplicate","coverage_unknown","duplicate_id","coverage_unknown"),
        ])


if __name__ == "__main__":
    unittest.main()
