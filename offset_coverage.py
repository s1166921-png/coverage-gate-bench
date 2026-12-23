"""Compose offline offset progress and independent roster closure checks.

This reads a recorded, ordered trace; it does not call a provider or close jobs.
Fixed-total offset semantics and trusted scope/snapshot/roster are prerequisites.
"""
from coverage_gate import evaluate, is_id
from pagination_progress import check_page


def evaluate_offset_trace(trace):
    """Return a closure decision, progress state, reason and pages checked.

    Cases use the original roster schema, a positive max_pages, and recorded
    pages containing group, snapshot, offset, total, and [child_id, status] rows.
    Malformed top-level inputs raise; invalid page evidence blocks closure.
    No actual reads or writes are performed.
    """
    cid, roster, pages, budget = (trace[k] for k in ("id","roster","pages","max_pages"))
    if not is_id(cid) or not isinstance(pages, list) or type(budget) is not int or budget <= 0:
        raise ValueError("expected case ID, ordered pages and positive integer max_pages")

    def result(decision, reason, progress_state, checked):
        return dict(id=cid, decision=decision, reason=reason,
                    progress_state=progress_state, pages_checked=checked)

    # Reuse roster validation before accepting any page evidence. With a valid
    # nonempty roster and no pages, the original evaluator reports missing_page.
    preflight = evaluate(dict(id=cid, roster=roster, pages=[]))
    if preflight["reason"] != "missing_page":
        return result(preflight["decision"], preflight["reason"], "not_started", 0)
    if not pages:
        return result("coverage_unknown", "missing_page", "not_started", 0)

    seen, anchor, converted = (), None, []
    for index, page in enumerate(pages):
        checked = index + 1

        def blocked(reason):
            return result("coverage_unknown", reason, "coverage_unknown", checked)

        if not isinstance(page, dict):
            return blocked("invalid_page")
        if (page.get("group"), page.get("snapshot")) != (roster["group"], roster["snapshot"]):
            return blocked("group_or_snapshot_mismatch")
        rows = page.get("rows")
        if not isinstance(rows, list) or not all(
            isinstance(row, list) and len(row) == 2 and is_id(row[0])
            and row[1] in ("open", "done") for row in rows
        ):
            return blocked("invalid_page_rows")

        offset = page.get("offset")
        progress = check_page(offset, seen, [row[0] for row in rows],
                              page.get("total"), anchor, pages_remaining=budget-checked)
        state = progress["state"]
        if state == "coverage_unknown":
            return blocked(progress["reason"])

        # Translate only validated observed offsets into the reference gate's
        # cursor-chain shape. These strings are local labels, not provider tokens.
        next_cursor = (f"offset:{progress['next_offset']}" if state == "continue" else None)
        converted.append(dict(group=page["group"],snapshot=page["snapshot"],
                              cursor="start" if offset == 0 else f"offset:{offset}",
                              next=next_cursor,rows=rows))
        if state == "end_candidate":
            if checked != len(pages):
                return result("coverage_unknown", "extra_page_after_end", state, checked)
            closure = evaluate(dict(id=cid,roster=roster,pages=converted))
            return result(closure["decision"],closure["reason"],state,checked)

        seen, anchor = progress["seen_ids"], progress["total"]

    # The last supplied page allowed progression, but no next page was recorded.
    return result("coverage_unknown","missing_page","continue",len(pages))
