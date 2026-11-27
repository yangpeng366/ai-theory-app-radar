# arXiv 直查台账（2026-11-27 轮）：材料本体 + 网络韧性/级联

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
