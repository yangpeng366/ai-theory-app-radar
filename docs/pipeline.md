# AI 理论 → 密码 / 物理 / 工程：雷达流水线

更新：2026-11-29  
仓库：本目录（F:\github\ai-theory-app-radar）
关联表：[项目方向](https://my.feishu.cn/base/Vb6pb5SJ4aWpEpsqPxvcR5Tqnte?table=tbl2XGd8bO10NBY5&view=vewK5iifVn)

## 1. 方向判断

## 1.1 选型原则：先基础、理论，且 AI agent 好论证

应用桶（密码 / 物理 / 材料 / 网络 / 工程）只作**外溢映射**，入池与开沙盒优先满足：

1. **陈述可机器检查**：定理 / 反例 / 复杂度陈述，能写成 Lean statement 或可复现算法规约
2. **假设边界清楚**：敌手模型、图类、概率空间、函数空间写得清
3. **agent 友好**：生成—报错—修正闭环短；少依赖实验装置与工艺参数
4. **外溢可后挂**：先站稳基础结果，再翻译到微晶玻璃 / 复杂网络 / 工程，不反过来用应用倒逼未证结论

**优先理论对象（agent 好啃）**

- 图与随机图：着色硬度、匹配、expander、阈值、Weisfeiler–Leman
- 近似与复杂度：UGC、Max-Cut、Vertex Cover、SDP 间隙
- 分析与 PDE 陈述：Vlasov–Maxwell 整体存在、Fourier 收敛（有 Comparator 者优先）
- 统计力学玩具模型：渗流、Ising / 自旋玻璃（当数学对象，不当材料配方）

**暂缓**

- 需要中试炉、显微表征、牌号工艺窗口才能「证伪」的材料命题
- 无 Lean / 无清晰算法规约、只靠新闻标题的「AI 证明」


AI 数学产出速度已超过人类审稿速度。跟进重点不是追每一个新仓库，而是跑通：

```text
监听产出 → 过滤可验证结果 → 映射到应用问题 → 最小成本复现 / 吸收新理解
```

「新产出」包括三类，任一即可入池：

1. **可编译形式化**：Lean 4 证明 / 形式化陈述
2. **新算法**：近似比、复杂度、构造、采样 / 计数方案
3. **新理解**：反例、阈值暴露、阈值/敌手模型重述、接口重组

已有本地资产可复用：`PNT_concepts/`、`宇宙学接口化闭环研究.md`、`D:\gitAll\cosmology-closed-loop`。

## 2. 流水线四步

### 2.1 监听

| 源 | 用途 |
|---|---|
| [openai/math](https://github.com/openai/math) | 规模最大的 AI 数学手稿库（**730 篇 / 375 族 / 最大族号 380**，2026-11-24 发布实测；约 41% 顶线结果有 Lean，分母按 730 计）。增量由 [`repro/monitor-upstream.py`](../repro/monitor-upstream.py) 自动盯 |
| [VibeMathed](https://vibemathed.com/) / [mrconter1/vibemathed](https://github.com/mrconter1/vibemathed) | 社区策展的 AI 参与数学结果清单 |
| [frenzymath/HolomorphicAnosov](https://github.com/frenzymath/HolomorphicAnosov) | 研究级猜想 + 完整形式化范本 |
| [MechMath/MechMath-agent-team](https://github.com/MechMath/MechMath-agent-team) | NL-Prover / FL-Prover / KB-Manager 模板 |
| arXiv 关键词 | `autoformalization` / `Lean 4` / `automated theorem proving` / `QKD formal proof` |

预警词（标题出现则优先点开）：

- 密码：branch number / S-box / MDS / lattice / SVP / NP-hardness
- 量子密码：QKD / BB84 / LOCC / entropic bound
- 控制与物理：Lyapunov / region of attraction / Vlasov–Maxwell / Heisenberg
- 工程算法：matrix multiplication / edit distance / bin packing / sparsest cut

### 2.1.1 计数口径（族 107 / 109 / 130 / 379）

同一结论被多个族号背书时，避免「一次结果记两次」的规则（2026-11-29 定，首个适用对象是 `ω=9/4`）：

1. **计数单位是「结论」不是「族」**。同一断言被多族陈述时**只计一次**，**主条目取最新且陈述最强的一族**；旧族保留其未被蕴含的独有子结论，标 `superseded-by:<新族号>`，**不重复计数**。
2. **蕴含只看陈述**：域（ℂ vs every field）、等式 vs 不等式、量词（∀C vs ∃c），不看族号先后；数值上更弱的界（如 `2.258 > 2.25`）视为被蕴含。
3. **证据等级不继承**：主条目挂自己的证据等级（论文 / 陈述+`sorry` / 已编译），不借用旧族的证据强度。
4. **共管判据（2026-12-07 定）**：两族**共用同一 scope 文档所列的 Comparator 挑战文件（且行号区间相同）**即共管；共管即按结论归并，不再用「同键不同强度」判。判据是**通用**的：不止 107 一对——凡两族的 `lean/docs/<族号>.md` 引用同一挑战文件的同一行区间，就得归并。

当前落地：族 107 的 `ω ≤ 9/4`（ℂ）与 `ω < 2.258`、`ω < 2.371054886006746`、`α > 0.465`、`ω(1,0.709,1) < 2.092` 五条，
在陈述层面均被族 379 的 `ω = 9/4`（every field）与矩形指数公式蕴含（逐条数值复核见
[`radar/2026-11-29-family379-formalization-gap.md`](../radar/2026-11-29-family379-formalization-gap.md) 第五节、`repro/family379-gap/check-gap.py` 的 `G9`），
故 `ω` 系列在雷达里只算 **1 条**，主条目归族 379。

共管面的机器可读索引：[`radar/conclusion-index.json`](../radar/conclusion-index.json)（族 → 结论 → 主张族 → 被蕴含族 → 判据 → 证据 → 边界），
门禁 `tools/check_conclusion_index.py`（离线、判据可判红），派生脚本 `repro/family379-gap/derive-conclusion-index.py`，
钉版证据 `repro/family379-gap/evidence/scope/`（上游 `openai/math` @ `0a7d702` 的**全库 252 份** scope 文档，取件脚本 `repro/family379-gap/fetch-scope-docs.py`（`--sync` 重钉、`--check` 离线复核）。

当前共管面（派生值，同一锚点 = 同一 Lean 陈述）：族 379 与 **107** 共用 3 个锚点（`MatrixExponent.lean`）、
与 **109** 共用 4 个（`NearSquareRootMultiplication.lean`、`MultitapeWeakETH.lean`）、与 **130** 共用 4 个（`ExactFourier.lean`、`UniformFourier.lean`）；
三族的 scope 措辞在 379 的对应小节里分别保留 0.982456 / 1.0 / 1.0 的 token 覆盖率（阈值 0.95），反向覆盖率均低于 0.95，故蕴含方向可判。

**全库普查（2026-12-08，2026-12-15 重钉复跑）**：把上述判据套到钉版 sha 的**全部 252 份** scope 文档（语句键 = 挑战文件 + 行号区间，稿件键 = preprint 目录），
共管族**恰好 3 对，且全与族 379 有关**（107 / 109 / 130），**没有第四对**；跨族共用的语句键 11 个、稿件 4 个。
12-15 重钉到上游 `0a7d702`（2026-12-12）后复跑：新增 4 族（381 四球面/光滑 Poincaré、382 算术张量几何与超越数、383 丢番图问题、384 Dedekind zeta 的扩展 RH），
四族与任何其他族既不共用语句键也不共用稿件 ⇒ **当前上游仍是恰好 3 对**。
共管族**恰好 3 对，且全与族 379 有关**（107 / 109 / 130），**没有第四对**；跨族共用的语句键 11 个、稿件 4 个。
普查结果落在 [`repro/family379-gap/data/corpus-overlap.json`](../repro/family379-gap/data/corpus-overlap.json)，
门禁 `tools/check_scope_census.py`（离线重建 + 与结论索引互校，判据各自可判红），构建器 `repro/family379-gap/build-corpus-census.py`。
口径提示：12-05 的普查按「挑战**文件名**」去重（得 5 个跨族共用文件），本普查按「文件 + 行号区间」三元组（得 11 个共用区间），两者不矛盾。

### 2.2 过滤（30 秒）

1. 有 Lean 目录，还是只有 PDF？
2. 声称「证明」时：`lake build` 能否过？（本机未装齐时先看 formalization.yaml / Comparator）
3. 依赖 mathlib 还是自造公理？
4. 有 history / revisions 吗？（openai/math 有 history.md）
5. 完整证明还是 lemma 片段？
6. 许可：Apache-2.0 / MIT 优先
7. **无 Lean 也可入池**：若贡献是新算法或新理解，单独标 `type=algorithm|insight`，不冒充「已验证定理」
8. **可执行复核桶（2026-10-29 增）**：产物是否自带「源码 + 命令记录 + 结果行 + 数值记录 + 校验器 + 边界声明」？齐备者第三方方可复跑；不齐者只作灵感
9. **形式化差距**：读到「Lean 只证到 X、论文主张 Y」时，先量差距——差距本身就是可交付物（新理解桶）

> 口诀：不能编译的当灵感；能编译的才当结论候选。新算法 / 新理解单独记账，不混进「已证」桶。

### 2.3 映射（扩展）

| 桶 | 映射问题 | 本地衔接 |
|---|---|---|
| 密码 / 复杂度 | UGC、Max-Cut / Vertex Cover、格覆盖、SDP 间隙、后量子归约 | — |
| 物理 / 宇宙学 | Vlasov–Maxwell、自旋玻璃、Heisenberg、渗流 | `宇宙学闭环` / cosmology-closed-loop |
| 材料 / 微晶玻璃 | 相变、玻璃化 / 晶化、渗流团簇、随机几何、第一性原理硬度 | 研究生微晶玻璃背景；优先「相变 + 显微结构网络」表述 |
| 复杂网络 | 渗流、expander、Ramanujan 图、随机图阈值、匹配 / 着色 | 已有 `networkx` 贡献线（recvriLOrYiTkY） |
| 工程算法 | 矩阵乘、编辑距离、装箱、Fourier 电路 | — |

材料线注意：AI 数学仓库很少直接写「微晶玻璃」。要翻译成可检索对象：

- glass / amorphous / crystallization / nucleation
- percolation / cluster / porous media
- phase transition / Ising / spin glass（作统计力学类比，不当材料结论）
- Voronoi / random geometry（显微组织几何）

复杂网络线注意：可与 networkx 贡献并行——雷达出定理/算法 → 评估能否变成 networkx issue / docs / 测试用例。

工程侧原则：**选一个本来就想证/想用的不等式或稳定条件**，不要从「AI 数学」倒推问题。

### 2.4 最小成本复现

1. 只抽 1 个最小定理 / 算法陈述
2. 先写清 statement（暴露隐藏假设）
3. 再补 proof / 复现实验
4. 失败路径也入库（对齐 MechMath KB-Manager）

本机暂不强制全量 `lake build` openai/math（仓库约 800MB+）。默认策略：

- 元数据与 `CONTENTS.md` / `formalization.yaml` 雷达扫描
- 只对入选条目做稀疏检出 / 单定理复现
- **不克隆整仓**：用 GitHub API / raw / CDN 按目录取件；>20MB 单文件走 `git/blobs` API 或支持 Range 的镜像分块（`gh-proxy.com`）
- Lean 工具链**已装好**（WSL `/root/.elan`，Lean 4.34.1，实测可编译，见 [`docs/lean-toolchain-setup.md`](lean-toolchain-setup.md)）；仍缺 Mathlib olean 缓存，故上游族模块暂不硬跑全量 build

### 2.5 审读与外推（2026-10-29 增）

AI 数学产出速度快于人类审稿，缺口不在求解，而在消化。陶哲轩的判断：AI 交卷后，谁来解释关键步骤、谁来回答同行疑问、发现问题后谁来跟进。可操作化为三段复核：

1. **数值一致性**：跑上游校验器，核存档记录内部自洽（≠ 归档认证 ≠ 实现证明）
2. **算术 / ABI 契约**：用上游 `abi-fp-probe` 核 binary64、舍入模式、`FLT_EVAL_METHOD`、ABI 位宽
3. **指令级核查**：查关键表达式是否按「分别舍入的 binary64」落地（仅看动态符号表没有 `pow` **不够**）

结论一律与边界同句：引用上游自述的适用范围，不替上游扩大结论。样本见 `radar/2026-10-29-family266-mub-dim6-review.md`，规程见 `repro/mub-dim6/README.md`。

### 2.6 外部通道（2026-10-29 增）

| 通道 | 性质 | 本仓位置 |
|---|---|---|
| [Simons 基金会 1500 万美元计划](https://www.simonsfoundation.org/news/simons-foundation-launches-15m-effort-to-help-mathematicians-navigate-ai-era/) | 基金会经公开提案流程发放；资助形式化验证项目、研讨会、审阅标准、工具 | 产出「可被提案采纳的工作包」——复核包与差距说明 |
| [mathcommunity/oai-math-revised](https://github.com/mathcommunity/oai-math-revised/) | 社区仓库，受邀参与修订 OpenAI 写稿，可申请 reviewer | 把复核结论与形式化差距整理成「写稿修订意见」投稿 |
| openai/math `history.md` | 部分稿件明写「即刻公开材料以便他人检验」（族 378 点名 Impagliazzo–Paturi–Williams 工作组） | 第三方独立检验本身即被邀请的行为 |

口径：1500 万是基金会项目池，非个人可申领奖金；现实位置是产出可被采纳的工作包。

## 3. 周常

- 周一：VibeMathed + arXiv + openai/math history
- 周三：挑 1 个仓库/条目，检查 Lean 或算法可复现性
- 周五：映射到密码 / Lyapunov / 安全归约 / 工程算法，写入本目录筛查笔记

## 4. 首轮结论摘要

详见 `radar/2026-10-21-first-pass.md`。

优先跟进三条（可立即开沙盒）：

1. **复杂度 / 密码邻域**：family 102 Unique Games + Max-Cut / Vertex Cover 硬度（有 Lean 标注）
2. **物理**：family 362 relativistic Vlasov–Maxwell（有 Lean）
3. **工程算法**：family 107 matrix multiplication ω≤9/4 或 121 edit-distance 近似（有 Lean）

旁路监听：HolomorphicAnosov（范本）、MechMath（生成-验证模板）、准 RH / Jacobsthal（衔接本地 PNT 线）。

## 5. 第二轮结论摘要（2026-10-29）

详见 `radar/2026-10-29-second-pass.md`。

- **主沙盒**：102 Unique Games（陈述卡完成，深度待续）
- **主执行面**：266 维六互偏基（可执行复核已完成：数值一致性 PASS、ABI 契约 PASS、`pow(...,2)` 指令级核查 PASS）
- **下轮主攻**：378 证伪 ETH——量化 Lean 界与论文界的差距，产出可核查的对照与换算说明
- **物理旁路**：376 强迫 Navier–Stokes 通用计算（按族陈述引用，不按媒体标题引用）

## 6. 第四轮结论摘要（2026-11-01）

详见 `radar/2026-11-01-fourth-pass.md`。

- **族 266 绿灯坐实**：此前从未真正通过（`fine.bin` 被截断 8.58 MB，校验器读残缺记录仍报 PASS）；
  补齐取件后校验器实跑 PASS、12 个关键文件哈希全中
- **两处真缺陷已修**：取件分块不校验末块长度；复核卡 `atlas.cpp` 的 sha 前缀少记一位导致漂移检测恒误报
- **族 378 差距说明复跑一致**：24 项 / FAIL 0 / 确证 1 处差距（`m ≤ Dn` 锐化界在取件范围内无对应陈述）
- **Lean 4.34.1 已装好并实测可编译**（WSL），只差 Mathlib olean 缓存（GB 量级）
- **上游增量**：自 10-30 起 `CONTENTS.md` / `history.md` 字节未变；两仓（上游 / 社区 fork）均为 721 篇 / 373 族 / 751 目录，已同步
- **增量监听已固化**：`python repro/monitor-upstream.py --with-community --deep` 即可复跑
