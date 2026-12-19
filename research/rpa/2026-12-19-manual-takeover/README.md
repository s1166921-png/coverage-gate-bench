# 人工接管后，机器人迟到的完成消息还能关单吗？
 
*RPA research note · 2026-12-19 · `2026-12-19-rpa-manual-takeover`*

**不能把旧回调当作当前任务已完成的证据。** 例如：机器人开始第 1 次处理，操作员接管，之后第 1 次处理才报告成功。按“最后收到的消息覆盖状态”，记录会被误关；按当前执行批次和接管状态校验，记录仍由人工处理。

## 一条命令复现 / Reproduce

在仓库根目录运行 Node.js（无额外依赖）：

```sh
node research/rpa/2026-12-19-manual-takeover/replay.mjs
```

| 方法 | 最终状态 | 逐事件状态 | 整条轨迹 |
| --- | ---: | ---: | ---: |
| 最后到达的消息覆盖状态 | 4/9 | 29/38 | 1/9 |
| 只接受符合当前执行批次和状态的结果 | 9/9 | 38/38 | 9/9 |

共有 3 条轨迹的基线最终状态碰巧正确，但中途出现过错误状态。对运营界面、告警或下游动作来说，只看最终状态会漏掉这类错误。

**边界。** 这是 9 条原创虚构轨迹，不是现有 14 条分页覆盖用例的更新。回放针对机器人迟到的结果，假设人工接管和归还指令已校验并按序处理；不测试旧人工指令重放。模拟重启保留状态，不证明真实持久化、外部动作取消、重复写入保护或人效。没有连接生产系统。

**English summary.** A late success callback from a prior attempt must not close a manually held task. In nine synthetic traces, last-arrival-wins matched 4/9 final states and 1/9 full traces; the attempt-and-state guard matched 9/9 on both. Operator commands are assumed valid and ordered. This is a local state replay, not a production or framework benchmark.

选题检查：[Hugging Face Daily Papers](https://huggingface.co/papers) 检查时最新可见为 12 月 18 日。本期是原创工程回放，不是论文复现。[Temporal 的工作流消息文档](https://docs.temporal.io/develop/typescript/workflows/message-passing)仅作设计参考，未运行 Temporal。
