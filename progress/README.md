# Progress

按时间倒序追加。每轮最少写：做了什么、证据、下一步。

## 2026-12-15 第二轮 · Comparator 重钉到 0a7d702（内容零变化）+ 更正上轮一处假漂移

- **更正**：上轮称「8 个 Comparator 源全部已变」是错的——探针拿上游 *git blob sha1* 比本地清单的 *sha256*，两种摘要不可能相等，故全判「已变」；实为 8/8 双摘要吻合、逐字节未变
- 新增 `fetch-comparator.py --verify <sha>`：不写盘地比对本地与上游（sha256 对 sha256、blob sha1 对 blob sha1，并核对 API 公布的 blob sha1）
- 重钉：8 份重取并重写清单，`ref_sha` 改钉 `0a7d702`，`content_changed_since_previous_pin` 为空 ⇒ 语料与 Comparator 现同钉于 `0a7d702`
- 复算：`check-gap.py` 12/12 PASS（G1/G3/G4 在重钉后仍成立）；conclusion-index PASS；scope-census PASS (252 documents, 3 pairs, 11 keys, 4 manuscripts)
- 记录更正：卡片 379 增附 G（并就地更正附 F 的错判）、progress 两份就地标注、AGENTS.md「实践与调试」增第 9 条「摘要要比同类」
- 边界：未改任何结论（锚点/结论/共管族一字未动）；只动钉版与校验；仍只做陈述面

## 2026-12-15 · 上轮遗留推送 + 语料重钉到当前上游 + 锚点漂移体检

- 补完上轮：12-08 的 commit `5ddca47` 已推 `origin/main`（该轮命令在 push 前被中断）；其 last-message 与飞书回写一并补上
- 上游漂移实测（main = `0a7d702`，2026-12-12）：scope 文档原 248 份**逐字节未变**、新增 4 族（381-384）；8 个 Comparator 源 ~~全部已变~~ **逐字节未变**（更正：探针拿 blob sha1 比 sha256 所致的假阳性，见 12-15 第二轮）
- 重钉：`fetch-scope-docs.py --sync`（248 保留 + 4 新增 + 0 漂移），语料升 **252 份**，清单改钉 `0a7d702`
- 普查重跑：共管**仍恰好 3 对**（107+379、109+379、130+379），新增四族与任何族都不共用语句键或稿件 ⇒ 当前上游仍无第四对
- 新脚本 `check-anchor-drift.py`：14 条行号锚点在 `0a7d702` **仍指同一处声明**（`anchors: 14, drifted: 0`）
- 证据：scope-census PASS (252 documents, 3 pairs, 11 keys, 4 manuscripts)；conclusion-index PASS；check-gap 12/12；pytest 66 passed；ruff 全过；encoding 340 files 0 problem
- 边界：未改任何结论（锚点/结论/共管族一字未动）；语料钉版 `0a7d702` 与 Comparator 钉版 `3344da5` ~~分属两个 sha~~（12-15 第二轮已把 Comparator 也重钉到 `0a7d702`，逐字节未变）

## 2026-12-08 · 全库普查：共管恰好 3 对，没有第四对

- 证据扩到全库：`repro/family379-gap/evidence/scope/` 现存上游 `openai/math` @ `3344da5` 的**全部 248 份** scope 文档（逐份核过字节数与 git blob sha1，248/248 吻合）
- 答案：共管**恰好 3 对**（107+379、109+379、130+379），跨族共用语句区间 11 个、稿件 4 个，**没有第四对**
- 新产物：`build-corpus-census.py` + `data/corpus-overlap.json` + `tools/check_scope_census.py`（离线重建 + 与结论索引互校，self-demo 五例判红）+ `test_scope_census.py`
- 取件坑：raw / jsDelivr / github raw 本轮全程超时，contents API 限 60 次/时 → 改走 git blobless + `git archive`；`core.autocrlf=true` 会把 LF 检出成 CRLF（`G4` 同型坑第二次出现），须先归一再比 sha
- 口径：12-05 按「挑战文件名」去重得 5 个跨族共用文件，本轮按「文件 + 行号区间」三元组得 11 个共用区间，两者不矛盾
- 证据：scope-census PASS (248 documents, 3 pairs, 11 keys, 4 manuscripts)；conclusion-index PASS；pytest 66 passed；ruff 全过
- 边界：仍只做陈述面；钉版为 2026-11-25，上游已前移到 `231fff3d`，换 sha 需重取重建

## 2026-12-07 · 共管面机器可读索引 + 2.1.1 扩到 107/109/130

- 钉版证据（新）：`repro/family379-gap/evidence/scope/{107,109,130,379}.md`，上游 `openai/math` @ `3344da5`；取件脚本 `fetch-scope-docs.py`（`--check` 离线复核）
- 新读数：在钉版 sha 上，107/109/130 的 scope 文档已更新到 2026-11 新稿，与 379 引用**完全相同**的 Comparator 锚点（共 3/4/4 个）
- 措辞覆盖率（token）：107→379 = 0.982456、109→379 = 1.0、130→379 = 1.0；反向 0.067/0.177/0.145 ⇒ 蕴含方向由文本定
- 新产物：`radar/conclusion-index.json`（7 条结论：族→结论→主张族→被蕴含族→判据→证据→边界）+ `derive-conclusion-index.py` + `tools/check_conclusion_index.py`（九项判据，`--self-demo` 六种改坏全红）+ `test_conclusion_index.py`
- 口径落定：`docs/pipeline.md` 2.1.1 增第 4 条共管判据；卡片 379 增附 D
- 证据：pytest 16 passed（本包）；`conclusion-index: PASS (7 entries, 3 co-managed, 14 anchors, 4 families)`；`fetch-scope-docs --check` 4/4；radar-index 13 cards 0 problem
- 边界：仅陈述面（未编译 Lean、未读 paper.pdf）；判据依赖上游 scope 措辞，上游改写即判红

## 2026-12-05 · 复核轮：族 379 跨族共管普查 + 论文侧页级锚点 + G4 平台坑修

- 触发与校准：飞书「下一步」仍指族 379 逐条表，但本地 HEAD 停在 `f02b42b`，而 `origin/main` 已有 `cb36cb9`（11-29）——该交付**已上远端**。故本轮不作重复交付，改为增量（先拉远端对齐，避免重做）
- 全库去重普查（新 `repro/family379-gap/dedup-census.py`）：248 个 `lean/docs/*.md`，稿件键 358→354（4 处重复全为跨族）、语句键 463→424（39 处重复中**仅 5 处跨族**，34 处是同文档内多行引同一挑战文件）
- 族 379 共管面：7 稿 = 自有 3 + 107 共管 2 + 109 共管 1 + 130 共管 1；8 个挑战键 = 自有 3 + 共管 5 ⇒ 去重口径不止适用于 107 一对
- 论文侧页级锚点（新 `repro/family379-gap/find-claim.py`）：`paper.pdf` 111 页实取，⌈n^9/4/2⌉ 见摘要 p.1、Theorem 1.1 p.1、Corollary 1.2 p.2、Lemma 2.4 p.2/p.9；与 G-06 结论一致
- 修平台坑：`G4` 因 `core.autocrlf` 在 Windows 恒红（哈希了检出字节）⇒ 改为 CRLF→LF 归一后再取 sha256/字节数（同 `33a5f47` 之法）
- 承前轮未落盘工作：第七轮卡 9.1/9.2 子 agent 复核补记一并入仓
- 证据：`pytest repro/family378-subexpsat repro/family379-gap` 53 passed；`check-gap.py` 12/12 PASS（Windows 亦全绿）；`dedup-census.py --self-demo` DETECTED；`find-claim.py` all anchors located
- 产出：`progress/2026-12-05-round.md`、`radar/2026-11-29-family379-formalization-gap.md` 附 A/B/C、`repro/family379-gap/{dedup-census,find-claim}.py` + `test_dedup_census.py`
- 边界：普查只覆盖 248 个 scope 文档；未取 `lean/OAI/**` 证明体；未编译 Lean

## 2026-11-29 · 族 379 形式化差距逐条表 + 先落 ⌈n^{9/4}/2⌉ + 定 107/379 去重口径

- 取件：8 个 `lean/ComparatorChallenges/*.lean` 实取（`ref_sha=3344da5`，字节+sha256 落 manifest），`CONTENTS.md` 哈希与 11-28 快照一致
- 对表：14 条 Comparator 行 × 7 条自述缺口（3 missing / 2 rate-only / 2 partial），14 锚点全落地，8/8 文件均为陈述面（合计 15 处 `sorry`）
- 先落：`⌈n^{9/4}/2⌉` 归为「缺输入引理 rank≥n^{9/4} + 缺非标量计数装置」；交叉点 n=82（n≤81 已被 ½·3n² 蕴含）
- 去重：107 的五条数值子结论均被 379 蕴含（含 `ω(1,0.709,1)=2.0616<2.092`），`ω` 系列只计 1 条，107 标 `superseded-by:379`
- 证据：`python repro/family379-gap/check-gap.py` → `RESULT: PASS (12 checks, 12 PASS, 0 FAIL)`；`--self-demo` 让 G1/G3 转红
- 产出：`radar/2026-11-29-family379-formalization-gap.md`、`repro/family379-gap/`、`docs/pipeline.md` 2.1.1
- 下一步：提 `nonscalarCost` 与 `rank ≥ n^{9/4}` 的陈述；查 `VPVNP` 证明模块是否已有 `(log n)^{1/12}`

## 2026-11-27 · 第七轮雷达：黎曼猜想声明分级 + 5 篇 arXiv 实取

- 触发：F 盘掉盘（原副本 `F:\github\`），工作副本迁至 `E:\gitAll\ai-theory-app-radar`（HEAD `18059a0`，与 origin/main 一致）
- 检索：元宝（深度思考）两轮定向检索，口径含「日期 + 编号 + 结论 + 可验证性 + 笔记本可复现」
- 取件：5 篇 arXiv 全部实取并记哈希（`2611.19594` / `2611.00517` / `2611.34546` / `2610.41622` / `2610.12426`），4/5 与元宝转述一致
- 结论：黎曼猜想声明进入「机器已认证（Lean FRO + Mathlib，四条标准全满足）/ 数学界未认可（无期刊、无人通读）」双轨态；应用侧无任何可量化参数修订
- 未命中：`alpo.ge` 主页无黎曼入口（`/riemann.pdf` 与首页同为 11 625 字节），4 页说明的取件点无法从主页复现
- 未核实：ETH 事件一手链（只拿到次级转述 + 第三方常数核算）、McEliece ePrint、材料 B 线全部编号、网络 C 线多数编号
- 产出：`radar/2026-11-27-seventh-pass.md`
- 下一步：判定模板固化；补取说明文档真实入口；为 `2611.00517` 写最小常数复算脚本进 `repro/`

## 2026-10-29 · 第二轮雷达：可执行复核跑通 + 形式化差距量化

- 触发：头条《我们完了，奥特曼曝数学家5天心路反转，陶哲轩：英雄时代退场》→ 定位第 48 条（`recvwuSTYb28w0`）
- 核实 openai/math：16 879★，719 篇 / 372 族；10/06 首版 722 篇，10/07 撤回 3 篇、修订 14 篇；10/26 新增族 378（证伪 ETH）与族 079（波方程局部光滑性）
- 外部通道：Simons 基金会 1500 万美元计划（公开提案流程，OpenAI 出 500 万）；`mathcommunity/oai-math-revised` 社区仓库（可申请 reviewer）
- 过滤口径扩为四桶，新增「可执行复核」与「形式化差距」
- 产出：`radar/2026-10-29-second-pass.md`、`radar/2026-10-29-family266-mub-dim6-review.md`、`repro/mub-dim6/`（取件脚本 + 复核规程）
- 证据：族 266 第三方复核三段全过——数值一致性 PASS（249 878 中心 / 151 744 086 对 / 22 379 fine / 88 批 / 163→1 127→0）、ABI 契约探针 PASS×2、`coverSeeds::run` 两处 `pow(...,2)` 指令级核查为六步独立舍入 binary64 运算
- 边界：未重跑全量数值；未验证归档与历史运行一致性（包内无哈希清单与机器记录）；Lean 仍只证「至多 5 个族」，论文「至多 3 个」未形式化
- 下一步：族 378 形式化差距说明（Lean 界 vs 论文界、编码换算）；投 `oai-math-revised` 修订意见；申请 Lean 工具链
- 取件经验：整仓 900MB 不克隆；jsDelivr 拒发 >20MB，`gh-proxy.com` 支持 Range 可分块；`raw`/`codeload` 当日时断时续，`api` 可达

## 2026-10-21 · 建仓 + 首轮雷达

- 新建本仓库，迁入流水线文档与首轮筛查
- 飞书行 `recvwuSTYb28w0` 已建；口径：基础理论优先、应用后挂
- 监听快检：openai/math / VibeMathed / HolomorphicAnosov / MechMath
- 下一步：family 102 陈述卡（假设 / 结论 / 风险 / 外溢）
## 2026-10-21 · 开源到 GitHub

- 补 LICENSE (MIT) / CONTRIBUTING / 公开 README
- 目标远程：https://github.com/yangpeng366/ai-theory-app-radar
- 用途：网络协作推进雷达、陈述卡与流水线
