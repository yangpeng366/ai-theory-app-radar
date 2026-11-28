# arXiv 直查台账（2026-11-27 ~ 11-28）：材料本体 + 网络韧性/级联 + N11/N13 分诊

用途：把「材料侧改走 arXiv cond-mat 直查 glass-ceramic 本体」「网络侧直查 cs.SI / physics.soc-ph
2026-09~11 listing」这两条落到可复查的查询串与编号条目上。只做**接口翻译**与分诊，
不写工艺结论、不写工程结论（`AGENTS.md`）。

查询通道：arXiv Atom API（`http://export.arxiv.org/api/query`），2026-11-27 本机实跑；
结果只按标题与分类分诊，**未读全文**。

## 一、材料侧：cond-mat 直查 glass-ceramic

查询串（窗口 2026-09-01 ~ 2026-11-27，`max_results=25`，按投稿时间倒序）：

```text
search_query=abs:"glass-ceramic" AND submittedDate:[202609010000 TO 202611272359]
```

结果：**0 条**。

为确认不是查询串写错，去掉时间窗再查一次（`abs:"glass-ceramic"`，`max_results=8`），
有结果，且最近一条是 2026-08-27：

| # | arXiv id | 日期 | 标题 |
|---|---|---|---|
| M1 | 2608.26685 | 2026-08-27 | BLANC: Discovering Patent White Space via Changes in Normalized PMI Between Multi-View Clusters |
| M2 | 2604.27399 | 2026-04-30 | Optical effects in Gaseous Electron Multipliers (GEMs) |
| M3 | 2603.15444 | 2026-03-16 | MACOR glass-ceramic based UHV cell for quantum technology applications |
| M4 | 2603.13221 | 2026-03-13 | Electromechanical Hysteresis in Phase Change Material Sb2S3 |

读数：`glass-ceramic` 作为**字面词**在 arXiv 全库都很稀（近 8 条跨一年多），本窗口零新增。
所以「材料侧直接查本体」这条路在本窗口**没有产出**，不是查询出错。下一轮要么
（a）放宽到 `glass ceramic` 两词与 `glass-ceramics` 复数，要么（b）按 `pipeline.md` 的翻译词
（crystallization / nucleation / percolation / Voronoi）查，再人工判断是否与微晶玻璃沾边。
本文件不据此给任何材料结论。

## 二、网络侧：cs.SI / physics.soc-ph 韧性 / 级联

查询串（同上窗口，`max_results=15`，按投稿时间倒序）：

```text
search_query=(cat:cs.SI OR cat:physics.soc-ph) AND (abs:resilience OR abs:cascading)
             AND submittedDate:[202609010000 TO 202611272359]
```

返回 15 条，按主题分三组编号（N 编号供后续引用；分诊状态待评）：

| # | arXiv id | 日期 | 标题 | 分组 |
|---|---|---|---|---|
| N1 | 2611.29191 | 2026-11-22 | Physical co-presence of workers is linked with the evolution of interfirm networks | 组织网络 |
| N2 | 2611.28811 | 2026-11-21 | Large Deviations and Critical Scaling in the Finite-Population Granovetter Threshold Model | 阈值级联 |
| N3 | 2611.20225 | 2026-11-15 | Disparity in Influence: A Fairness Evaluation of Centrality Measures in Complex Networks | 中心性 |
| N4 | 2611.15949 | 2026-11-11 | Efficient Influence Minimization via Source-Integrated Sampling | 影响抑制 |
| N5 | 2611.13919 | 2026-11-10 | EAGLE: Early Identification of Information Propagation Sources … | 源识别 |
| N6 | 2611.12256 | 2026-11-09 | Predictability of Collective Behavior in Networks of LLM Agents | LLM 群体 |
| N7 | 2611.07585 | 2026-11-05 | CasHyper: … Asymmetric Influence in Cascade Prediction via Hypercomplex Algebra | 级联预测 |
| N8 | 2611.01706 | 2026-11-01 | Agent-Based Disruption Simulation on an Edge-Level Product-Annotated Supply Network … | 供应链中断 |
| N9 | 2610.37112 | 2026-10-27 | Decoupling Procedural and Outcome Fairness in Seed Allocation for Influence Maximization | 影响最大化 |
| N10 | 2610.35738 | 2026-10-26 | Fuji: The Shape, Composition, and Spread of Demand Bursts on Robinhood Chain | 需求爆发 |
| N11 | 2610.33927 | 2026-10-24 | Interplay Between Network Heterogeneity and Activation Thresholds in Global Cascades | 阈值级联 |
| N12 | 2610.32502 | 2026-10-23 | Fast and Scalable Influence Estimation in the Independent Cascade Model … | 级联估计 |
| N13 | 2610.30745 | 2026-10-22 | Core-periphery structure induces double phase transitions in information cascades | 相变/级联 |
| N14 | 2610.29714 | 2026-10-21 | Condensation and optimal targeting of repeated forcing in heterogeneous networks | 定向扰动 |
| N15 | 2610.26428 | 2026-10-19 | Systemic collapse emergence from climate-induced perturbations in transportation networks | 系统性崩塌 |

初筛意见（只按标题，不构成结论）：

1. **与雷达现有数学对象最近的**：N11、N13——阈值/相变语言，可翻译成渗流与随机图阈值问题；
   N2 是有限总体 Gr(anovetter) 阈值模型的大偏差，属可写清假设的统计力学式对象。
2. **可变成 networkx 侧接口的候选**：N12（独立级联影响估计的复杂度/采样口径）、
   N4/N9（影响最小化/最大化的采样算法）——先看是否给出可复现算法与复杂度陈述，再决定要不要开卡。
3. **暂不跟进**：N1、N6、N8、N10、N15 依赖领域数据或仿真设定，AI agent 不易独立复核。

## 三、边界

- 只做了「检索 + 标题分诊」，没有下载 PDF、没有读摘要全文、没有复现任何数字。
- 材料侧零结果不等于「该领域无进展」，只等于「本窗口该字面词无新增」。
- 网络侧条目未做任何数学陈述核对；要进 `radar/` 必须先按 `docs/verdict-template.md` 填 S1–S4。
- 下一步若开卡，优先级：N11 / N13（相变语言）→ N12（算法口径）→ 其余不动。

## 四、第二轮（2026-11-28）：材料词形重查 + N11/N13 分诊

### 4.1 材料：三种词形、同一窗口，全部 0 条

窗口 2026-09-01 ~ 2026-11-28，逐条实跑：

| 查询 | 结果 |
|---|---|
| `abs:"glass-ceramic"` | 0 |
| `abs:"glass ceramic"` | 0 |
| `abs:"glass-ceramics"` | 0 |
| `ti:"glass ceramic"` | 0 |

窗口与 API 没坏：同一窗口 `cat:cond-mat.mtrl-sci` 返回近期论文（如 2611.34900 / 2611.34847 / 2611.34780）。
所以是**这几个字面词在本窗口确实没有命中**，不是查询写错。

退回词元 AND 再查一次（同窗口）：

```text
search_query=(abs:glass AND abs:ceramic AND abs:crystallization) AND submittedDate:[…]
```

返回 1 条：`2610.10874`（2026-10-07）*Ceramic Materials: From Atomic Bonding and Processing to
Microstructure, Functional Properties, and Biomedical Applications* —— 综述，只在「陶瓷 / 显微结构」
层面沾边，不构成微晶玻璃的可翻译对象。

读数：材料线继续按「本体字面词」追是低产出的。下一轮二选一：按 `pipeline.md` 翻译词
（crystallization / nucleation / percolation / Voronoi）查，或把材料线降为季度复核。

### 4.2 网络侧 N11 / N13：按模板分诊，本轮不开卡

取到摘要原文（arXiv API，2026-11-28）：

| 编号 | 类目 | 摘要声称的结论 | 证据形态 |
|---|---|---|---|
| N11 `2610.33927` | physics.soc-ph, cond-mat.stat-mech | Watts 阈值模型 + beta 分布阈值 + beta-binomial 度分布；从无穷小种子分析级联起始，识别两条边界，其中一条产生对数修正 | 解析 + 数值，摘要未给公式编号、未提代码 |
| N13 `2610.30745` | physics.soc-ph | 随机块模型构造的核–边网络（$r,\mu,\alpha$ 三参数）出现全局级联窗口；上边界处经两阶段级联产生双相变，类型随参数由 discontinuous-continuous 变 discontinuous-discontinuous | 解析 + 数值（摘要级），未提代码 |

按 `docs/verdict-template.md` 逐条：

- **S1 陈述正确：不可判** —— 只有摘要，没有公式/定理编号与逐字锚点；摘要里的「两条边界」「对数修正」无法核对量词与适用范围。
- **S2 可编译：不可判** —— 无 Lean、无随稿代码；摘要未声明复现包。
- **S3 证的是该命题：不可判** —— 没有可对照的命题-证明配对。
- **S4 证明有效：不可判** —— 同上。

判定：两篇都停在 `雷达命中`，**本轮不开卡**。理由有两条，缺一不可：

1. 证据形态不够：建模 + 仿真类结果，摘要层面拿不出可判红的检查；开卡就会写成「论文说」，
   正是 `docs/verdict-template.md` 要防的那种糊法。
2. 不是 AI 产出：本仓的主线是「AI 数学声明」，这两篇是应用侧文献；按 `pipeline.md` 2.3
   只能作接口翻译，不进 `radar/`。

开卡触发条件（满足任一才重开）：

- (a) 给出可写下的边界方程或阈值公式，并附数值代码/数据；
- (b) 结论能翻成随机图阈值或渗流定理的陈述，且可机器检查；
- (c) 作者放出可复跑的复现包（命令 + 结果 + 数值记录）。

在满足之前，N11/N13 只作为「相变语言」的翻译素材留在本台账，不占卡片目录。

## 五、第三轮（2026-11-28）：材料改走翻译词 + N12 分诊

### 5.1 材料：翻译词有产出，但不是可翻译对象

上一轮定的两条退路，本轮走 (b)：按 `pipeline.md` 2.3 的翻译词直接查（窗口 2026-09-01 ~ 11-28，
`sortBy=submittedDate`，逐条实跑）：

| 查询 | 命中总数 | 首条 |
|---|---|---|
| `abs:"crystallization" AND abs:"nucleation"` | 33 | 2611.30575 量子成像下的非线性磁化反转 |
| `abs:"percolation" AND cat:cond-mat.stat-mech` | 38 | 2611.29537 临界渗流上手性随机行走的精确超扩散指数与 hull 探索 |
| `abs:"Voronoi" AND abs:"microstructure"` | 1 | 2609.22666 GRAINSMITH：多晶原子模拟模型生成器 |

读数与上一轮相反：**字面词 0 命中不是「没论文」，是「没人用那个词」**。翻译词一放开就是几十条，
但全部是材料/统计物理的实验与建模文献，不是 AI 数学产出；能挂到雷达上的对象（可写下的阈值、
可复算的指数）只有两条：

- `2611.29537`：临界渗流上的**精确**超扩散指数——「精确」意味着可对数，是本窗口唯一可能做成
  数值比对的对象；但它属统计物理论文，按 `pipeline.md` 2.3 只能作接口翻译，不进 `radar/`。
- `2609.22666`：Voronoi/多晶模型生成器——显微组织几何的**工具**，可作以后「显微结构网络」表述的
  参照实现，不构成待复核结论。

决定：材料线不再按窗口逐轮查。理由：字面词零产出、翻译词产出但与雷达主线（AI 数学声明）不同源；
把材料线降为**季度复核**，下次触发点写进 `[NEXT-FOCUS]`，不再每轮占用窗口。

### 5.2 网络侧 N12：基准论文，仍不开卡

`2610.32502`（*Fast and Scalable Influence Estimation in the Independent Cascade Model*，2026-10-23）
摘要实取：把 IC 模型的解析近似统一到一个框架（时间表示 / 保留的传播信息 / 聚合规则），
做首次大规模跨族比较，提出二阶动态消息传递（second-order dynamic message passing）在
每个网络上取得最低池化中位误差；并指出 IC 激活概率精确计算是 #P-hard。

按 `docs/verdict-template.md`：

- **S1 不可判**：摘要无定理编号、无近似比、无误差界，只有基准结果（中位误差）。
- **S2 不可判**：摘要未声明代码或复现包。
- **S3/S4 不可判**：无命题-证明配对，也无「算法 + 复杂度陈述」可写下的形式。

判定：与 N11/N13 同处置，停 `雷达命中`，不开卡。补一条与那两篇不同的理由：N12 是**基准论文**，
它的可复核形态是「同一份网络与种子集上重跑中位误差」，需要作者放数据与实现；本轮拿不到，
不是我不做。重开条件同理：放出代码 + 数据 + 误差表，即可按 S2 收一条 `algorithm` 类候选。
