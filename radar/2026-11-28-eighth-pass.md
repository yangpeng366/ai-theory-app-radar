# 第八轮（2026-11-28）：上游新增族 379/380 —— 形式化覆盖 10/10，计数器三处对不上

日期：2026-11-28  
仓库：[yangpeng366/ai-theory-app-radar](https://github.com/yangpeng366/ai-theory-app-radar)（公开仓，`main`）  
上游：`openai/math` @ `main`，2026-11-24 发布 → **730 手稿 / 375 族 / 761 个预印本目录**  
复跑：`python repro/upstream-delta-20261124/check-delta.py`（离线，7 项检查）  
飞书行：`recvwuSTYb28w0`（AI理论→密码/物理/材料/网络应用雷达）

---

## 一、监听：本轮抓到的是新族，不是新论文

`sources` 与 `history` 两个字节流都变了。`repro/monitor-upstream.py --deep --with-community` 实跑：

```text
== openai/math ==
  CONTENTS.md: CHANGED
  history.md: CHANGED
  manuscripts: 721 -> 730 | families: 373 -> 375 | max family: 378 -> 378
  preprints/ directories: 751 -> 761
  NEW history section: November 24, 2026
  NEW history section: November 23, 2026
```

`max family` 仍是 378，说明 monitor 的族号是从 `CONTENTS.md` 抽的，而**新增两族的标题行不以 `**` 开头**——
它们带 `<a name="family-379"></a>` 前缀，被 `^\*\*` 锚点漏掉（见下 C6）。这不是上游的问题，是本仓工具链的解析陷阱。

新增族（`history.md` 11-24 一节）：

| 族 | 主题 | 手稿数 | 一句话 |
|---|---|---|---|
| 379 | 欧氏张量几何及其在复杂度与组合上的应用 | 7 | 张量「价格」给出算术层级的严格分离；ω=9/4（任意域）；素数与哈密顿圈电路下界；向日葵指数界 |
| 380 | 强多项式时间线性规划 | 2 | 确定性强多项式 LP（Smale 第九问题）；有界单纯有理多面体图直径超多项式（否定多项式 Hirsch 猜想） |

## 二、对账：7 项检查，5 过 2 警

`check-delta.py` 把「release note 里的文字」和「三个计数器」做算术对账。本轮输出（原样）：

```text
C1  PASS families 373->375 (delta +2) vs 2 families announced [379, 380]; highest anchored family 380
C1b PASS manuscripts 721->730 (delta +9) vs preprint dirs 751->761 (delta +10)
C2  PASS preprint dirs 751->761 (delta +10); 10 named new dirs, 10 seen in listing
C3  WARN manuscript delta +9 != 10 titles listed in history (9 on 11-24 + 1 on 11-23); one manuscript is unaccounted for in the counter
C4  WARN history prints '300 / 719 = ~42%' -> 41.7% (arithmetic fine) but denominator 719 != current 730 manuscripts; the printed ratio is stale by 11
C5  PASS 10/10 new dirs registered in lean/formalization.yaml (186 sources registered in total)
C6  PASS families anchored with <a name>: [379, 380]; bold headings 375, of which line-start 373 (a naive ^**NNN. count undercounts by 2)
```

三处读数，按重要性排：

1. **手稿计数器少 1**（C3）。`history.md` 明写「nine manuscripts across two result families」+11-23 的
   *VP and VNP are different* = 10 篇；预印本目录也确实多了 10 个（C2 实取 761 条目录、10 个新名全中），
   但手稿计数器只 +9。**目录与文字对得上，计数器差 1**。原因未查（要逐目录比对历史清单），本轮只记事实。
2. **形式化比例的分母过期**（C4）。`history.md` 印的是 `300 / 719 = ~42%`；当前手稿是 730。算术本身没错
   （300/719 = 41.7%），但 719 是上一版的数字，现在的口径应为 300/730 = 41.1%。差值 11 篇，属文内不自洽，
   不影响结论，只影响引用时的口径。
3. **`^\*\*` 会漏两族**（C6）。375 个族标题里 373 个行首是 `**`，族 379/380 带锚点前缀。
   本仓 `monitor-upstream.py` 的 `max family` 因此停在 378 —— 这正是「监听漏报」的机制，不是上游丢数据。

## 三、形式化覆盖：逐族量化（本轮的主要产物）

`lean/docs/<族>.md` 是上游自己给的「形式化范围」说明，每条主张都挂到
`ComparatorChallenges/*.lean#L行号`。按表行计数：

| 族 | Comparator 行 | 上游自述「未形式化」条数 | 覆盖形态 |
|---|---|---|---|
| 379 | 14 | 7 | 7 篇手稿各有一段；每段先写证到的版本，再点名没证的上界 |
| 380 | 9 | 0 | 两篇手稿合并在 9 行里，未见「未形式化」措辞 |

族 379 的 7 条自述缺口（原文摘，全部带 `remains unformalized`）：

```text
- 无限维实 Hilbert 空间上的推广
- n×n 网格的 n^{Ω((log n)^{1/12})} 下界
- 只逼近次数-N 系数的电路 exp(c(log N)^2/(loglog N)^2) 下界
- J≥1 个独立乘积的 Ω(Jn√log n) 下界（单个乘积也未形式化）
- 精确整数除法与整数平方根的上界/条件下界
- 每个边长 n≥2 处 ⌈n^{9/4}/2⌉ 个非标量乘除门的下界
- 规模 ≤k 的集合的阈值 B_r^k，log B_r=O((log r)^4(loglog 2r)^{5/2})
```

读数：**这次的形式化不是「顶线结果全证」而是「主干证、定量锐化留口」**。
最扎眼的一条是 `⌈n^{9/4}/2⌉` 门数下界——族 379 的标题级结论（ω=9/4，任意域）被 Comparator 覆盖，
而把 9/4 变成「每个边长处的具体门数下界」的那一步没有形式化。这条差距是可量化的，也是下一轮该做的表。

## 四、分诊：映射到雷达桶，以及为什么本轮不进沙盒

| 族 379 的结论 | 雷达桶 | 能不能复现 |
|---|---|---|
| ω=9/4 over every field | 工程算法（矩阵乘） | 不能。没有可执行工件；且与 **族 107**「Matrix multiplication with exponent at most 9/4」（over ℂ）撞题 |
| permanent 电路下界，**characteristic two 之外** | 密码 / 复杂度 | 不能。**char 2 被明确排除**，所以不能引到 GF(2^k) 上的密码假设；这条边界必须与结论同句写 |
| Hamiltonian cycle 下界 over every field | 复杂度 | 不能。同上，无工件 |
| 向日葵指数界（固定花瓣数） | 组合 | 不能。形式化只到 fixed-base r-petal，阈值 B_r^k 未证 |
| 有限阿贝尔 Fourier 变换对数指数 1/2；单带整数乘 n(1+log n)^{1/2+o(1)} | 工程算法 | 不能。同上 |
| 族 380：强多项式 LP（Smale 第 9）；Hirsch 反例限 **bounded simple rational** 多面体 | 优化 / 几何 | 不能。无工件；rational 限定是硬边界 |

「不能复现」的具体含义：两族的 `preprints/<dir>/` 只有 `README.md` / `build/*.tex` / `paper.pdf`，
**没有** 族 266 那种 `atlas.cpp` + `fine.bin` + Python 校验器的组合。所以
`docs/pipeline.md` 2.5 的三段复核（数值一致性 / ABI 契约 / 指令级核查）本轮**不适用**——
不是没做，是没有可做的对象。按 `docs/verdict-template.md`，S1 陈述正确不可判（只读标题级摘要与形式化范围说明，
未逐条对定理编号），S2 无独立编译，S3/S4 无命题-证明配对 → 停 `雷达命中`，**不进 `radar/` 开卡**。

与族 107 的重复关系是本轮唯一的新理解：同一句「ω≤9/4」现在有两个族号背书，一个限 ℂ、一个称任意域。
下一轮要先定记账口径（合并还是标注取代），否则同一结果会被计两次。

## 五、边界声明

- **上游适用范围**：以上全部引自 `CONTENTS.md` 的族摘要、`history.md` 的发布说明、`lean/docs/379.md`/`380.md`
  的形式化范围段；**未读任何 `paper.pdf`**，未逐条核对定理编号与量词。
- **本机做了什么**：拉三个字节流与两个族文档、按表行计数、跑 7 项算术对账、验证 10 个新目录在
  `lean/formalization.yaml` 里都有 source 登记（10/10）、把证据文件与其 sha256 落进快照并逐字节复核（3/3 命中）。
- **本机没做什么**：没编译 Lean、没跑 Comparator、没复现任何数值、没查 C3 那 1 篇手稿的归属。
- **不能推出的结论**：不能推出族 379/380 的定理成立；不能说上游发布有错——C3/C4 是**文档计数不一致**，
  不是数学错误；也不能因为「形式化 10/10 登记」就说「结论已验证」，登记的是 source，不是 kernel check。

## 六、下一轮

1. 把族 379 的 14 条 Comparator 行与 7 条自述缺口对成一张逐条表（`radar/` 里可开「形式化差距」卡，
   体例照族 378 那张），先解决 `⌈n^{9/4}/2⌉` 一条。
2. 定族 107 与族 379 的去重口径，并写进 `docs/pipeline.md` 2.1 的计数说明。
3. 修 `monitor-upstream.py` 的族号抽取：从 `^\*\*` 改成同时匹配 `<a name="family-N"></a>`，
   否则下一次带锚点的族照样漏（本轮 C6 已给可判红的检查）。
