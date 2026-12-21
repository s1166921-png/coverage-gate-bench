# RPA 运行显示成功，为什么还是复现不了？

*RPA research note · 2026-12-21 · `2026-12-21-rpa-trace-readiness`*

任务成功只说明记录了一个结果，不说明还留着足够的证据复盘。一个失败任务如果保留了匹配的证据，反而可能更容易排查。

[Ageval v1 预印本](https://arxiv.org/abs/2612.28044v1)把活动日志和文件快照配对。[v0.11.0 发行说明](https://github.com/ZJU-REAL/ageval/releases/tag/v0.11.0)提到，已结束的尝试默认清理恢复文件；保留工作区不等于保留恢复文件。本实验借鉴这个区别，不运行 Ageval。

## 一条命令复现 / Reproduce

在仓库根目录运行 Node.js，无额外依赖：

```sh
node research/rpa/2026-12-21-trace-readiness/replay.mjs
```

| 判断规则 | 正确识别是否具备复盘材料 |
| --- | ---: |
| 只看运行是否成功 | 1/8 |
| 日志、快照和回放输入都存在 | 5/8 |
| 三者都指向所选运行、配置和检查点 | 8/8 |

例如，快照指向检查点 3，日志前缀和回放输入却指向检查点 4。文件看似齐全，但不能用它们核对第 4 个检查点。检查日志时核对的是对应前缀，而不是要求整份追加日志只含一个检查点。

这是 8 个原创虚构案例，只检查声明的引用是否匹配，假设这些引用可信。不证明文件真实完整、回放一定成功、外部动作可以安全重跑或业务提效。未访问生产系统，原 14 条分页覆盖数据未改。

**English summary.** A successful run is not necessarily ready for diagnosis. In eight synthetic cases, result status alone matched 1/8 labels; artifact presence matched 5/8; matching the run, configuration, and checkpoint across all three references matched 8/8. This checks evidence readiness, not actual replay or external side effects.

选题来源：[Hugging Face Daily Papers，12 月 18 日](https://huggingface.co/papers/date/2026-12-18)，为本次检查可见的最近一期。
