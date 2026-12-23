# 同一段等待时间，单位一换，机器人为什么误报？

RPA 研究 · 2026-12-23 · `2026-12-23-rpa-unit-drift`

一段等了 30 分钟的任务，原接口返回 30，新接口返回 1800 秒。如果机器人仍把数值当分钟，会误报超时。反过来，90 分钟变成 1.5 小时，也可能漏报。接口读取成功不等于数值的含义没变。

## 一键复现 / Reproduce

下载本目录的 [replay.mjs](./replay.mjs)，用 Node.js 运行，不需要安装依赖：

```sh
node replay.mjs
```

以 60 分钟作为纯虚构的阈值（达到即 overdue），对同样六段物理时长构造原单位和变化单位两组输入，再测试四种无效或无法确定的输入：

| 测试组 | 固定按分钟理解 | 核对单位再换算 |
|---|---:|---:|
| 原单位，六段时长 | 6/6 | 6/6 |
| 同六段时长，秒或小时 | 1/6 | 6/6 |
| 单位缺失、不支持、冲突或数值无效 | 0/4 | 4/4 |

每组计正确分类次数；最后一组的正确输出为 unknown，不是正常或超时。两组时长成对共享预期，并非十二个独立观察样本。查看 JSON 输出可定位每个误判。

## 设计与边界

规则先检查数值、字段单位和可信的对应 schema 单位是否一致，再换算成统一时长；单位缺失或矛盾时不按数值大小猜测。60 分钟不是现实业务 SLA。此处不验证 schema 来源的真实性、生产接口、异常率、人效或任何实际系统变更，也不包含真实运单、公司代码或写操作。

方法参考：[TwinEnv-Bench v2 (arXiv:2612.28863v2)](https://arxiv.org/abs/2612.28863v2)，12 月 19 日修订，[作者仓库](https://github.com/TraceLite-AI/TwinEnv-Bench/tree/1e5539bba326a88a8e4ea74cb61950fdf2de6fb3)。该论文见于 [12 月 21 日 Hugging Face Daily Papers](https://huggingface.co/papers?date=2026-12-21)。12 月 23 日早间核对时当日列表尚不可用，最近可用列表为 12 月 22 日；本期选用已准备好且独立复跑的前期候选。只借鉴单一表示变化的成对对照设计；没有运行论文基准或模型，也没有复制作业。

**English summary:** A successful read can still change meaning when duration units drift. A fixed-minute rule passes 6/6 canonical inputs but only 1/6 paired seconds/hour inputs. A unit/schema agreement check with normalization passes 6/6 both times and abstains on 4/4 invalid or unresolved fictional inputs. This is a toy rule replay, not real-world reliability or model performance.
