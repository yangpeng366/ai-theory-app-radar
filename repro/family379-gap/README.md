# `family379-gap` — 族 379 形式化差距的逐条台账与可判红检查

配的卡片：[`radar/2026-11-29-family379-formalization-gap.md`](../../radar/2026-11-29-family379-formalization-gap.md)。
上游：`openai/math` @ `3344da5`（2026-11-25）的 `lean/docs/379.md` + `lean/ComparatorChallenges/` 8 个文件。

只做三件事：**逐字留档**（引文与锚点）、**算术复算**（门数界与 107/379 蕴含）、**判红**（12 项检查）。
不编译 Lean、不读 `paper.pdf`、不判断任何定理真假。

## 文件

| 文件 | 用途 |
|---|---|
| `check-gap.py` | 唯一执行入口：12 项检查 `G1..G12`，离线 |
| `fetch-comparator.py` | 重新取 8 个 Comparator 源并重写 `manifest.json`；`--check` 只比对不写 |
| `data/comparator-rows.json` | 14 条 Comparator 行 → 文件 / 行区间 / 声明名 |
| `data/gaps.json` | 7 条自述缺口：论文侧原文、Lean 侧替代、类型、边界、下一动作 |
| `comparator/*.lean` | 8 个上游源文件（字节与 sha256 见 `manifest.json`） |
| `comparator/manifest.json` | 取件回执：`ref_sha`、`fetched_at`、每文件字节/哈希/行数/`sorry` 数 |
| `evidence/contents-107.txt` | `CONTENTS.md` 族 107 段原文（去重口径的依据） |
| `evidence/contents-379.txt` | `CONTENTS.md` 族 379 整节原文（7 篇手稿段 + 族级段） |

`CONTENTS.md` 本地取件的 sha256 是 `568e79e5c9d7bd33dc8ab33d3ad841de84109735d8fdcc9a41f29459705f3410`，
与 `repro/upstream-delta-20261124/snapshot-20261128.json` 的回执一致。

## 复跑

```bash
python repro/family379-gap/check-gap.py            # 12 项，人读
python repro/family379-gap/check-gap.py --quiet     # 只打汇总
python repro/family379-gap/check-gap.py --self-demo # 内存里改两处，G1/G3 应转红
python repro/family379-gap/fetch-comparator.py --check
```

本轮实测（2026-11-29）：

```text
RESULT: PASS (12 checks, 12 PASS, 0 FAIL)
G1 after mutation: FAIL (expected)
G3 after mutation: FAIL (expected)
```

## 十二项检查在查什么

| id | 检查 | 失败含义 |
|---|---|---|
| `G1` | 快照里 7 条 `remains unformalized` 句子逐字在 `lean-docs-379.md` 里 | 本地留档被改过，或快照与文档不同步 |
| `G2` | 表行数 = 快照 `comparator_rows` = 文档锚点行数 = 14 | 漏了一条 Comparator 行 |
| `G3` | 14 个锚点解析到文件行，且区间内有该声明（允许命名空间前缀） | 锚点漂了，或声明名记错 |
| `G4` | 8 个源文件的字节与 sha256 与 `manifest.json` 一致，`ref_sha` 是 40 位 | 取件被换过，或哈希没更新 |
| `G5` | 8 个文件都含 `sorry`，`MatrixExponent.lean` 恰 3 处 | 误把陈述面当证明面 |
| `G6` | `⌈n^{9/4}/2⌉` 逐 n 落在 `[exact, exact+1)`，且不超朴素 `n³`（n=2..2048） | 取整或公式写错 |
| `G7` | 与 `1.5n²` 的交叉点恰在 n=82，n=81 是等号点 | 「新在哪」的读数被改坏 |
| `G8` | `Gate` 无除法构造子、无 `rank`/`nonscalar` 字样、`cost` 对加减乘都记 1 | 计数装置已具备（那就是差距描述过期） |
| `G9` | 379 的五条数值蕴含（`9/4=2.25<2.258<2.371…`、`ω(1,0.709,1)=2.0616<2.092`、`α=1/2` 恰为确界） | 去重口径的依据不成立 |
| `G10` | 去重规则写在 `docs/pipeline.md` 与卡片里 | 规则只停在口头 |
| `G11` | 7 条差距：3 missing / 2 rate-only / 2 partial；边界与下一动作非空 | 表体退化成状态描述 |
| `G12` | 卡片点名 7 条差距、两个计数、门数界、`repro/family379-gap` 路径 | 卡片与台账脱钩 |

## 边界

- **PASS 的含义有限**：它说「文本与算术跟表对得上」，不说上游定理为真，也不说 Lean 侧无证明——证明体在 `lean/OAI/**`，本轮未取。
- **G-02/G-03/G-04 的率**只按取件文本判定；若证明模块里已有对应率，结论要改，改法是更新 `data/gaps.json` 的 `status`，不动检查器。
- `3n²−o(n²)` 秩下界是外部文献输入，`G7` 只用它做对照，不验证它。
