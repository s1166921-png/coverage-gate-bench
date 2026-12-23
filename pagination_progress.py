"""Read-only progress gate for fixed-total offset pagination.

This does not fetch pages, authenticate source IDs, or prove complete coverage.
A caller must preserve a trusted scope/snapshot and decrement its own page budget.
"""

def _id(value):
    return isinstance(value, str) and bool(value.strip())


def _total(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdigit():
        try:
            return int(value)
        except ValueError:
            pass
    return None


def check_page(offset, seen_ids, rows, total, expected_total=None, *, pages_remaining=1):
    """Return whether to permit the next offset, end as a candidate, or stop unknown.

    rows is an already type-checked list of stable string IDs from the current
    page, not a raw provider response. seen_ids is the accepted prior prefix.
    pages_remaining counts additional requests allowed after this page.
    """
    prior = tuple(seen_ids) if isinstance(seen_ids, (list, tuple)) else ()
    normalized = _total(total)

    def result(state, reason, next_offset=None, accepted=prior):
        return dict(state=state, reason=reason, next_offset=next_offset,
                    seen_ids=accepted, total=normalized)

    if not isinstance(seen_ids, (list, tuple)) or not all(map(_id, prior)) or len(set(prior)) != len(prior):
        return result("coverage_unknown", "invalid_prior_ids")
    if type(offset) is not int or offset != len(prior):
        return result("coverage_unknown", "invalid_offset")
    if normalized is None or (expected_total is not None and _total(expected_total) is None):
        return result("coverage_unknown", "invalid_total")
    if offset > 0 and expected_total is None:
        return result("coverage_unknown", "missing_total_anchor")
    if expected_total is not None and normalized != _total(expected_total):
        return result("coverage_unknown", "total_changed")
    if type(pages_remaining) is not int or pages_remaining < 0:
        return result("coverage_unknown", "invalid_budget")
    if not isinstance(rows, list) or not all(map(_id, rows)):
        return result("coverage_unknown", "invalid_rows")
    if len(set(rows)) != len(rows) or set(prior).intersection(rows):
        return result("coverage_unknown", "duplicate_id")
    after = offset + len(rows)
    if after > normalized:
        return result("coverage_unknown", "count_exceeds_total")
    if after == normalized:
        return result("end_candidate", "reported_total_reached", accepted=prior+tuple(rows))
    if not rows:
        return result("coverage_unknown", "no_progress")
    if pages_remaining == 0:
        return result("coverage_unknown", "page_budget_exhausted")
    return result("continue", "new_ids_observed", after, prior+tuple(rows))
