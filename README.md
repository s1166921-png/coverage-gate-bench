# Coverage Gate Bench

**All observed children are done** is not the same as **all expected children are done**.

A small, dependency-free benchmark for deciding whether a grouped workflow can close when its child records arrive in pages. The cases are fictional and contain no production data. This tool makes no network requests or writes to operational systems.

[Hugging Face dataset and interactive case preview](https://huggingface.co/datasets/yzc666/coverage-gate-bench).

## Reproduce

Python 3.10+:

```sh
python coverage_gate.py < cases.json
python -m unittest -v
```

The first-page baseline closes whenever every visible first-page child is done. It mistakenly closes **11 of 12 cases that should not close**. The reference checker matches **14/14** labels in this designed suite: 2 close, 1 confirmed-open, 11 coverage-unknown. These are hand-designed edge cases, not population accuracy or evidence of a vendor defect.

- A fictional group has 51 items. The first 50 are done. If item 51 was not fetched, coverage is unknown; if item 51 is observed open, the group stays open.
- Equal counts do not prove equal membership. Duplicated children, wrong groups, and inconsistent snapshots also prevent closure.
- The reference checker requires a separately trusted group roster tied to the same snapshot, a complete cursor chain, exact child IDs, and a terminal observation for each item. It cannot authenticate a roster or detect a source that lies about its snapshot; establish that contract upstream. Exit 0 means a report was produced, not that every case may close.

中文：只看到前 50 件都完成，不等于第 51 件也完成。若无法证明成员已查全，先保留监控；若查到仍未完成的成员，明确标记为未完成。这个实验只使用虚构样例，不接任何业务系统。

## Design references

- [Kubernetes API concepts: chunked lists](https://kubernetes.io/docs/reference/using-api/api-concepts/#retrieving-large-results-sets-in-chunks): continuation and stable collection snapshots.
- [GS1 EPCIS AggregationEvent](https://ref.gs1.org/epcis/AggregationEvent): explicit child identity as a domain design precedent. This fixture is not an EPCIS implementation.
