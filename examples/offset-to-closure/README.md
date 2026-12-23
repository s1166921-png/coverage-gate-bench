# Offset pagination → independent closure gate
## RPA 分页成功不等于可以关单

The [offset-progress guard](../pagination-progress/README.md) can reach a reported total without proving that the returned IDs are the expected children. This small adapter composes that guard with the existing independent roster check over a recorded offset trace. It never sends a request or closes a workflow.

**Try it from the repository root (Python 3.10+, no dependencies):**

```sh
python examples/offset-to-closure/replay.py
python -m unittest -v
```

The first command prints four JSON rows for fictional group G1. Its independently supplied roster is A, B, C. The reported total is 3; each trace observes A and B done on its first page.

| Last page | Progress | Closure decision |
|---|---|---|
| C done | end_candidate | close |
| X done (wrong ID) | end_candidate | coverage_unknown: roster_mismatch |
| C open | end_candidate | keep_open |
| A done (duplicate) | coverage_unknown | coverage_unknown: duplicate_id |

Three paths reach the reported total. Only the first matches the actual roster and has all existing statuses done. These are four designed offline examples, not measured provider performance or a production closure rate.

## Input and output

```python
from offset_coverage import evaluate_offset_trace

report = evaluate_offset_trace({
    "id": "example",
    "roster": {"group": "G1", "snapshot": "S1", "ids": ["A", "B", "C"]},
    "max_pages": 3,
    "pages": [
        {"group": "G1", "snapshot": "S1", "offset": 0, "total": 3,
         "rows": [["A", "done"], ["B", "done"]]},
        {"group": "G1", "snapshot": "S1", "offset": 2, "total": 3,
         "rows": [["C", "done"]]},
    ],
})
assert report["decision"] == "close"
```

- Pass the separately trusted group roster and snapshot, not a roster reconstructed from returned records. The caller must isolate the authorized source/account/tenant before building this trace; group and snapshot labels alone are not an access-control check. The observed pages are an ordered, complete-prefix recording of actual request offsets and normalized responses; they are not arbitrary raw API payloads. The provider must guarantee fixed-total offset semantics where the next offset is the accumulated row count.
- The adapter validates identity, snapshot, offset, IDs, total stability and page budget by reusing the progress guard; after an end candidate, it translates validated observed offsets into the reference gate's local cursor labels. They are not provider tokens. An extra recorded page after the end candidate or a missing next page blocks closure.
- The reference coverage gate then checks exact roster membership and child statuses. A missing or empty roster, truncated trace or ambiguous coverage cannot become a close result. Invalid top-level inputs may raise; callers must treat errors as blockers. This replay does not authorize any provider access, rule out a dishonest snapshot, check live write state, or execute retries, requests or closure.
- `pages_checked` counts recorded pages inspected by the local function before it returns, **not** real requests made or saved. Even a close result is a decision for the supplied trusted inputs, not evidence that a business record was closed.

中文：第一道检查解决分页是否推进，第二道检查解决成员是否查全、是否全部完成。总数达到但查到的成员不是原名单，仍然需要保留监控。离线验证不操作物流系统。

22 new tests and all 19 existing tests passed against authored fixtures, including count mismatch, zero reported rows, wrong scope, changed total, budget, overlapping/duplicate rows, truncated trace and extra page after end. The original modules and fixture labels remain unchanged.
