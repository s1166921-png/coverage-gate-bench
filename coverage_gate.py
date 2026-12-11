"""Offline synthetic benchmark: require complete evidence before closing a group."""
import json
import sys

def is_id(x):
    return isinstance(x, str) and bool(x.strip())

def evaluate(case):
    cid, roster, pages = (case[k] for k in ("id", "roster", "pages"))
    if not is_id(cid) or not isinstance(pages, list):
        raise ValueError("expected a nonempty case ID and a list of pages")
    for p in pages:
        if not isinstance(p, dict) or not all(is_id(p.get(k)) for k in ("group", "snapshot", "cursor")):
            raise ValueError("expected page group, snapshot and cursor")
        if p["next"] is not None and not is_id(p["next"]):
            raise ValueError("invalid next cursor")
        if not isinstance(p["rows"], list) or not all(
            isinstance(row, list) and len(row) == 2 and is_id(row[0]) and row[1] in ("open", "done")
            for row in p["rows"]
        ):
            raise ValueError("invalid page rows")
    first = pages[0]["rows"] if pages else []
    naive = bool(first) and all(s == "done" for _, s in first)

    def result(decision, reason):
        return dict(id=cid, decision=decision, reason=reason, naive_close=naive)

    if roster is None:
        return result("coverage_unknown", "no_authoritative_roster")
    if not isinstance(roster, dict) or not all(is_id(roster.get(k)) for k in ("group", "snapshot")):
        raise ValueError("expected authoritative roster group and snapshot")
    ids = roster["ids"]
    if not isinstance(ids, list) or not all(is_id(x) for x in ids):
        raise ValueError("invalid roster IDs")
    expected = set(ids)
    if not expected or len(expected) != len(ids):
        return result("coverage_unknown", "empty_or_duplicate_roster")

    cursor, cursors, seen = "start", set(), {}
    for p in pages:
        if (p["group"], p["snapshot"]) != (roster["group"], roster["snapshot"]):
            return result("coverage_unknown", "group_or_snapshot_mismatch")
        if cursor is None or p["cursor"] != cursor or cursor in cursors:
            return result("coverage_unknown", "broken_cursor_chain")
        cursors.add(cursor)
        for child, status in p["rows"]:
            if child in seen:
                return result("coverage_unknown", "duplicate_child")
            seen[child] = status
        cursor = p["next"]
    if cursor is not None:
        return result("coverage_unknown", "missing_page")
    if seen.keys() != expected:
        return result("coverage_unknown", "roster_mismatch")
    if any(s == "open" for s in seen.values()):
        return result("keep_open", "confirmed_open_child")
    return result("close", "all_expected_children_done")

def main():
    try:
        cases = json.load(sys.stdin)
        if not isinstance(cases, list) or not cases or not all(isinstance(c, dict) for c in cases):
            raise ValueError("expected a nonempty array of cases")
        output = [evaluate(c) for c in cases]
        if len({r["id"] for r in output}) != len(output):
            raise ValueError("duplicate case IDs")
    except (KeyError, TypeError, ValueError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2))
    return 0  # report generated; individual decisions may block closure

if __name__ == "__main__":
    sys.exit(main())
