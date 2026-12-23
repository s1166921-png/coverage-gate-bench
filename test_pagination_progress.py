import unittest
from pagination_progress import check_page

class PageProgressTests(unittest.TestCase):
    def test_raw_response_unparsed(self):
        self.assertEqual(check_page(0, (), {"records":["a"]}, "3")["reason"], "invalid_rows")
    def test_empty_page_before_end(self):
        self.assertEqual(check_page(1, ("a",), [], 3, 3)["reason"],"no_progress")
    def test_duplicate_prevents_next_request(self):
        self.assertEqual(check_page(1, ("a",), ["a"], 2, 2)["reason"],"duplicate_id")
    def test_later_page_total_changed(self):
        self.assertEqual(check_page(1, ("a",), ["b"], 3, 2)["reason"],"total_changed")
    def test_positive_progress_then_end_candidate(self):
        first=check_page(0, (), ["a","b"], "3")
        self.assertEqual((first["state"], first["next_offset"], first["total"]), ("continue",2,3))
        last=check_page(2, first["seen_ids"], ["c"], "3", first["total"])
        self.assertEqual((last["state"],last["next_offset"],last["seen_ids"]),("end_candidate",None,("a","b","c")))
    def test_reported_empty(self):
        self.assertEqual(check_page(0, (), [], 0)["state"],"end_candidate")
    def test_overshoot(self):
        self.assertEqual(check_page(0, (), ["a","b"], 1)["reason"],"count_exceeds_total")
    def test_bad_totals(self):
        for total in (None,True,-1,"-2","2.5","",2.0):
            with self.subTest(total=total):
                self.assertEqual(check_page(0, (), [], total)["reason"],"invalid_total")
    def test_wrong_offset(self):
        self.assertEqual(check_page(2, ("a",), ["b"], 3)["reason"],"invalid_offset")
    def test_duplicate_in_page(self):
        self.assertEqual(check_page(0, (), ["a","a"], 3)["reason"],"duplicate_id")
    def test_invalid_id(self):
        self.assertEqual(check_page(0, (), [""], 1)["reason"],"invalid_rows")
    def test_budget_exhausted(self):
        self.assertEqual(check_page(0, (), ["a"], 2, pages_remaining=0)["reason"],"page_budget_exhausted")
    def test_missing_anchor_on_later_page(self):
        self.assertEqual(check_page(1, ("a",), ["b"], 2)["reason"],"missing_total_anchor")
    def test_invalid_prior(self):
        self.assertEqual(check_page(2, ("a","a"), ["b"], 3, 3)["reason"],"invalid_prior_ids")
    def test_invalid_budget(self):
        self.assertEqual(check_page(0, (), ["a"], 2, pages_remaining=True)["reason"],"invalid_budget")

    def test_no_further_request_when_blocked(self):
        for rows in ({}, [], ["a","a"]):
            result=check_page(0, (), rows, 3)
            self.assertEqual((result["state"],result["next_offset"],result["seen_ids"]), ("coverage_unknown",None,()))

if __name__=="__main__":
    unittest.main()
