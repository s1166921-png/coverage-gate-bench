# A well-formed RPA handoff is not necessarily usable

**2026-12-25 | Offline synthetic regression, not a model benchmark.**

A robot reports a shipment exception with a correct-looking next step, but the action opens another shipment. A schema check alone cannot establish a usable handoff.

## Run in seconds

From this directory with Node.js 18+ (no dependencies, no network):

```sh
node replay.mjs
```

Nine authored fictional artifacts have independent expected accept/reject labels. Both rules inspect the same serialized JSON. The baseline accepts a parsed artifact containing five non-empty strings. The stricter rule also checks the independently supplied requested job, latest source snapshot, source state, action label and the actual destination resolved in a toy read-only registry.

| Fictional control | Shape only | Evidence + destination |
|---|---|---|
| Correct route / correct queue (2) | accepts | accepts |
| Invalid JSON | rejects | rejects |
| Wrong job | accepts | rejects |
| Stale source | accepts | rejects |
| Wrong state | accepts | rejects |
| Correct label, wrong destination | accepts | rejects |
| Broken destination | accepts | rejects |
| Wrong action | accepts | rejects |

Correct decisions: **3/9 vs 9/9**. The cases are designed to exercise these conditions; no model accuracy, production error rate, human efficiency or real browser navigation was measured. The toy destination lookup establishes only a mapping inside the fixture, not the actual source's truth, authorization, freshness, availability or behavior. No automated action is taken; a pass means ready for review, not that a job should be closed. Real deployments need an independently authorized current source and actual non-mutating action verification.

## Research context

The December 25 HF daily list was not available at check time (HTTP 400); the December 24 list included Zhen Fang et al., [See2Work, arXiv:2612.39200v1](https://arxiv.org/abs/2612.39200v1), submitted December 23. Section 3.4 separates artifact validity, substantive assessment and functional checks. The author's [project site](https://see2work.github.io/) links the [official repository at the inspected revision](https://github.com/CostaliyA/See2Work/tree/aa837085850b4cdb044c312f64458ff0712b1c2b). We use this design distinction as inspiration only; we did not download or run See2Work tasks, compare its models, import code/data, or reproduce the paper results.

## 中文速读

RPA 生成了格式正确的排障交接单，不代表同事能直接处理：显示“检查路线”，实际目标可能指向另一票。这里用 9 个独立标注的虚构样例，对比仅验格式（3/9）和同时核对当前来源与只读动作目标（9/9）。这是规则玩具回放，不是真实物流系统或模型评测；未连接任何生产环境。 
