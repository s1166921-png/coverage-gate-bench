# Offset-pagination progress guard · RPA 分页防空转

**Stop before issuing the same page request again.** A successful HTTP response can contain an unexpected wrapper object, an empty record list, or duplicate IDs. A loop that only checks a reported total may keep requesting the same offset. This offline helper checks progress before permitting the next read; it never makes a request itself.

## Try in 30 seconds

From the repository root, Python 3.10+, no dependencies:

```sh
python examples/pagination-progress/replay.py
python -m unittest -v
```

The first command prints four JSON lines with the simulated requested offsets and the stopping reason. Both loops have a three-read budget; the deliberately simple cap-only baseline adds row counts (even duplicates) and stops when it reaches the latest reported total.

| Fictional provider | Cap only: offsets | Progress guard: offsets | Guard result |
|---|---|---|---|
| Normal pages | 0, 2, 4 | 0, 2, 4 | end_candidate |
| Duplicate second page | 0, 2, 4 | 0, 2 | coverage_unknown: duplicate_id |
| Empty second page | 0, 2, 2 | 0, 2 | coverage_unknown: no_progress |
| Total changes 5 → 6 | 0, 2, 4 | 0, 2 | coverage_unknown: total_changed |

In the duplicate case the cap-only loop counts A/B twice, reaches five rows, and never observes C/D. A page cap bounds work but cannot prove coverage. The guard avoids one simulated additional read in each of the three fault cases and leaves the normal three-read path intact. This is a deterministic offline example, not a network benchmark or a measured time saving.

中文：第一条命令直接展示两个策略的读取偏移量和停止原因。三种异常都在第二次读取后停止，正常分页仍完成三次读取；任何结果都不代表业务已经完成。

Or import the helper:

```python
from pagination_progress import check_page

bad = check_page(0, (), {"records": ["A"]}, "3")
assert bad["state"] == "coverage_unknown"
assert bad["next_offset"] is None

first = check_page(0, (), ["A", "B"], "3", pages_remaining=1)
assert first["next_offset"] == 2
last = check_page(2, first["seen_ids"], ["C"], "3",
                  first["total"], pages_remaining=0)
assert last["state"] == "end_candidate"
```

| State | Meaning |
|---|---|
| continue | A validated, nonduplicate page advanced the offset; another read is allowed within the caller's remaining budget. |
| coverage_unknown | Stop; no next offset. Diagnose invalid shape/ID, duplicate, no progress, total change, missing total anchor, count overflow, budget or offset. |
| end_candidate | Count reached the reported total. **Not proof of coverage or workflow completion.** |

The caller must extract stable string IDs from the correct, authorized response schema; pass accepted prior IDs and the first normalized total on each later page; and track and decrement an actual page budget across reads. The helper never changes request state or executes retries. A blocked page is not appended in the returned accepted prefix. A trusted snapshot/roster and existing [coverage gate](../../coverage_gate.py) are still needed before closing a grouped task. Even matching counts do not prove the source returned the right IDs.

中文：先检查每轮是否获得新的有效 ID，确认偏移量推进、总数锚点未变、预算未耗尽，再允许下一次读取。如果异常就标记覆盖未知，不能默认完成。达到总数也只是收尾候选，不是所有实际记录已经获取的证明。

## Demand and verification

[n8n issue #47173](https://github.com/n8n-io/n8n/issues/47173) was open on Dec 23, 2026: a developer reported repeated first-page requests in ActiveCampaign Get Many with raw-response mode. The [latest stable n8n@3.7.4 release](https://github.com/n8n-io/n8n/releases/tag/n8n%403.7.4) and [pagination helper at that tag](https://github.com/n8n-io/n8n/blob/n8n%403.7.4/packages/nodes-base/nodes/ActiveCampaign/GenericFunctions.ts) were inspected. The helper still uses array-style accumulation on the raw response and loops based on the count. A local one-step JavaScript check with an original fictional object yielded zero appended records and unchanged offset despite a positive reported total; no live n8n instance or external API was run. This example is an independent reusable pre-read guard; it is not an upstream patch or a claim to fix the reported node.

18 existing unit tests plus one new command-line replay test passed locally using authored fixtures. No real contacts, API keys, provider data or production integration.
