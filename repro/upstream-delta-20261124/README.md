# `upstream-delta-20261124` — openai/math 2026-11-23/24 增量的对账与形式化覆盖

抓的是「上游发布说明」和「三个计数器」之间的算术关系，以及新族的形式化覆盖。
不评价数学结论，不编译 Lean，不读 `paper.pdf`。

## 为什么单独一个目录

`repro/monitor-upstream.py` 只报「变了 / 没变」。这一轮上游一次性加了两族十篇，
变更本身没有信息量——**有信息量的是「note 里说了几篇」和「计数器涨了几」对不上**。
对账逻辑要有自己的可判红检查，所以单独放，不塞进 monitor。

## 文件

| 文件 | 用途 |
|---|---|
| `check-delta.py` | 唯一的执行入口：离线对账 / 在线比对 / 重写快照 |
| `snapshot-20261128.json` | 事实快照：计数器、基线、10 个新目录名、每族的表行数与自述缺口、5 个字节流的 sha256 |
| `lean-docs-379.md` / `lean-docs-380.md` | 上游形式化范围说明的本地留档（快照里的 sha256 就是这两个文件） |
| `history-20261128.md` | 上游 `history.md` 的本地留档 |

## 复跑

```bash
# 离线：只用快照，不联网
python repro/upstream-delta-20261124/check-delta.py

# 在线：重新读上游，逐项打印与快照的漂移（不改快照）
python repro/upstream-delta-20261124/check-delta.py --fetch

# 重写快照（需要 PyYAML；--write 会覆盖 snapshot-20261128.json）
python repro/upstream-delta-20261124/check-delta.py --write

# 证明检查器不是恒绿：内存里把 preprint_dirs +1，再跑一遍，C1b/C2 应变红
python repro/upstream-delta-20261124/check-delta.py --self-demo
```

本轮实测（2026-11-28）：

```text
RESULT: PASS (7 checks, 0 FAIL, 2 WARN)
```

## 七项检查在查什么

| id | 检查 | 失败含义 |
|---|---|---|
| C1 | 族数增量 = 发布说明点名的族数，且最高锚点族号一致 | 有一族没进 `CONTENTS.md`，或族号抽取错 |
| C1b | 手稿增量 = 目录增量 − 1 | 计数口径变了，需要重新解释基线 |
| C2 | 目录增量 = 说明里点名的目录数，且这些目录在 GitHub 列表里都在 | 说明与仓库不一致 |
| C3 | 手稿增量 = 说明里列出的篇数 | **WARN**：说明与计数器差 1 篇（本轮就是这个状态） |
| C4 | 说明里印的形式化百分比分母 = 当前手稿数 | **WARN**：分母过期（719 vs 730） |
| C5 | 每个新目录都在 `lean/formalization.yaml` 里有 source 登记 | 说明里的「附带 Lean」不成立 |
| C6 | 族标题里行首 `**` 的数量 < 总数，且总数 = 族数 | 族号抽取会被锚点前缀漏掉 |

C3/C4 判 WARN 不判 FAIL：发布说明与计数器可以合法地不同步，这是**文档口径**问题，
不该让脚本红；但要每次都把它打出来，否则引用「42%」的人不会知道分母是旧的。

## 环境

Python 3.11.5 / Windows / PyYAML 6.0.1。`--fetch`/`--write` 走
`api.github.com`（`Accept: application/vnd.github.raw`）；离线模式零网络。
