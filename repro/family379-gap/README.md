# `family379-gap` — 族 379 形式化差距的逐条台账与可判红检查

配的卡片：[`radar/2026-11-29-family379-formalization-gap.md`](../../radar/2026-11-29-family379-formalization-gap.md)。
上游：`openai/math` @ `0a7d702`（2026-12-12）的 `lean/docs/379.md` + `lean/ComparatorChallenges/` 8 个文件（两者同钉；`3344da5` 为上一钉，字节相同）。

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

---

## 2026-12-05 复核轮增补

### 新增两个工具

| 文件 | 用途 |
|---|---|
| `dedup-census.py` | **全库去重普查**：拉（或复用）上游全部 248 个 `lean/docs/*.md`，在两个键（稿件 preprint 目录 / 语句 Comparator 挑战文件）上统计引用数、去重数与重复结构，并打印每一处重复的共管文档；`--self-demo` 在内存里植入一个重复以证明普查能发现它 |
| `find-claim.py` | **论文侧页级锚点**：取 `paper.pdf` 本体（111 页）与稿件 README，逐页抽文定位 `⌈n^9/4/2⌉` 的四处出现（摘要 p.1、Theorem 1.1 p.1、Corollary 1.2 p.2、Lemma 2.4 p.2/p.9），并重核 Lean 侧：挑战文件恰 3 条指数陈述、`Gate.cost` 对加减乘一律记 1、唯一的 `⌈` 是线维取整函数 |
| `test_dedup_census.py` | 离线 pytest（5 例）：跨文档重复、同文档内重复行、无重复、语句键计数、自检路径 |

```bash
python repro/family379-gap/dedup-census.py --docs-dir ./docs    # 普查（离线，复用已下的 scope 文档）
python repro/family379-gap/dedup-census.py --self-demo          # 证明普查能发现重复
python repro/family379-gap/find-claim.py --out $env:TEMP\f379  # 论文侧页级锚点
```

### 修掉一个平台坑：`G4` 在 Windows 恒红

**症状**：本包发布后，Windows 工作区跑 `pytest repro/family379-gap` 必红，`G4` 把 8 个源文件全判为「sha256/bytes 不符」；Linux 的 CI 全绿。

**原因**：`core.autocrlf=true` 时 Windows 检出是 CRLF、Linux 检出是 LF；`check_manifest` 哈希的是**检出字节**、比的是 `os.path.getsize`，而 manifest 记的是上游 LF 字节。与 `radar/index.json` 当初同型（commit `33a5f47`）。

**对策**：`G4` 改为先做 CRLF/CR → LF 归一，再取归一后的文本算 sha256 与字节数（新增 `normalized_bytes()`）。改完 Windows 与 Linux 同绿。

### 另一个坑：pytest 文件名必须全仓唯一

CI 一行跑两个包（`pytest repro/family378-subexpsat repro/family379-gap`），而本包原名 `test_check_gap.py` 与 family378 包的同名文件撞名：包内无 `__init__.py` 时 pytest 按 basename 认模块，收集阶段就报 `import file mismatch`（远端 `cb36cb9` 的 offline self-test 就是因此红）。本包已改名为 `test_family379_gap.py`；**以后新增测试文件，basename 须全仓唯一**。

## 共管面的机器可读索引（2026-12-07 增）

把 `docs/pipeline.md` 2.1.1 的去重口径从「族 107 一对」扩到 107/109/130，并把共管面写成可复跑的台账。

| 文件 | 用途 |
|---|---|
| `fetch-scope-docs.py` | 按钉版 sha 取四族 scope 文档（`lean/docs/{107,109,130,379}.md`）并记 sha256；`--check` 离线复核 |
| `evidence/scope/*.md` | 上游全库 **252 份** scope 文档（钉版 `0a7d702`，字节与 sha256 见 `evidence/scope/manifest.json`） |
| `fetch-comparator.py --verify <sha>` | 不写盘地把本地 8 份与上游比对（sha256 对 sha256、blob sha1 对 blob sha1） |
| `derive-conclusion-index.py` | 离线派生共管结构：共用稿件、共用锚点（同一行号区间）、scope 文本 token 覆盖率 |
| `../../radar/conclusion-index.json` | 结论级索引：族 → 结论 → 主张族 → 被蕴含族 → 判据 → 证据 → 边界 |
| `../../tools/check_conclusion_index.py` | 索引门禁（离线，九项判据 + `--self-demo` 六种改坏全判红） |
| `test_conclusion_index.py` | 门禁与派生层的离线回归测试（basename 全仓唯一） |

```bash
python repro/family379-gap/fetch-scope-docs.py --check          # 钉版证据未漂
python repro/family379-gap/derive-conclusion-index.py            # 打印共管面
python tools/check_conclusion_index.py                          # 索引门禁
python tools/check_conclusion_index.py --self-demo               # 六种改坏全判红
```

本轮实测（2026-12-07）：

```text
conclusion-index: PASS (7 entries, 3 co-managed, 14 anchors, 4 families)
self-demo: 6 mutation(s) all detected
```

**边界**：索引只管陈述面的归并；未编译 Lean、未读 `paper.pdf`。共管判据依赖上游 scope 文档的写法，上游改写措辞即需重取（`fetch-scope-docs.py` 与门禁会判红）。

## 全库普查：共管恰好 3 对（2026-12-08 增）

把共管判据套到上游**全库**，问一句「还有没有别的共管族」。取件与读数都在本仓内离线可复现。

| 文件 | 用途 |
|---|---|
| `evidence/scope/*.md` | 上游 `openai/math` @ `0a7d702`（2026-12-12）的**全库 252 份** scope 文档（清单与逐份 sha256 / git blob sha1 见 `evidence/scope/manifest.json`） |
| `check-anchor-drift.py` | 复核 14 条行号锚点在当前上游是否仍指同一处声明（分 `same` / `moved` / `gone-upstream`） |
| `build-corpus-census.py` | 确定性构建全库普查结果 |
| `data/corpus-overlap.json` | 普查结果：计数、11 个跨族共用语句键、4 个共用稿件、3 对共管族 |
| `../../tools/check_scope_census.py` | 普查门禁（离线重建 + 与结论索引互校，`--self-demo` 五例判红） |

```bash
python repro/family379-gap/fetch-scope-docs.py --check   # 252/252 与上游 blob 一致
python repro/family379-gap/fetch-scope-docs.py --sync --ref <sha>   # 重钉到新 sha（保留已有的、补取新增的、报出漂移的）
python repro/family379-gap/check-anchor-drift.py --ref <sha>      # 锚点是否漂移
python repro/family379-gap/derive-conclusion-index.py --families all --census
python repro/family379-gap/build-corpus-census.py     # 重建普查结果
python tools/check_scope_census.py                   # 普查门禁
python tools/check_scope_census.py --self-demo        # 五种改坏全判红
```

本轮实测（2026-12-08）：

```text
scope-census: PASS (252 documents, 3 co-managed pair(s), 11 shared statement key(s), 4 shared manuscript(s))
self-demo: 5 mutation(s) all detected
anchors: 14, drifted: 0
```

### 取件坑（2026-12-08 实测）

- **raw / jsDelivr / github raw 三条正文通道本轮全程超时**，只有 api.github.com 与 git 协议可用；contents API 限 60 次/时，取不动 248 份。
  正文改走 `git clone --filter=blob:none` + `git archive`（约 9 分钟，懒取 blob）。
- **`core.autocrlf=true` 会把归档的 LF 检出成 CRLF**：248 份的 git blob sha1 全部不匹配，归一后 248/248 吻合。
  故取件与核对都先归一（`core.autocrlf=false` + CRLF→LF）。这是 `G4` 同型坑的第二次出现。
- 口径差异：按「挑战文件名」去重得 5 个跨族共用文件（12-05 普查），按「文件 + 行号区间」三元组得 11 个共用区间；两者不矛盾，别混用。
- **上游会动，钉版要能重钉**：`fetch-scope-docs.py --sync --ref <sha>` 会逐份核 blob sha1（保留已有的、补取新增的、**报出已变而保留不动的**），
  再重写清单；2026-12-15 实测：248 保留 + 4 新增 + 0 漂移。另 8 个 Comparator 源上游**全变**，故行号锚点另需 `check-anchor-drift.py` 体检。
- **声明名可能带命名空间**：`theorem IntegerMultiplication.sub_nlogn_integer_multiplication` 的裸名是 `sub_nlogn_integer_multiplication`，
  比对时要同时索引限定名与裸名（与 `G3` 同约定），否则会误报「不在钉版里」。
python repro/family379-gap/fetch-comparator.py --verify 0a7d702ba75db81ba09de7600adeefcd637588c1
python repro/family379-gap/check-anchor-drift.py --ref 0a7d702   # 锚点是否漂移
