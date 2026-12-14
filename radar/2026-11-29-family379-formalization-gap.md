# 族 379：形式化差距逐条表（14 条 Comparator 行 × 7 条自述缺口）

日期：2026-11-29  
来源：[openai/math](https://github.com/openai/math) `lean/docs/379.md` @ `0a7d702`（2026-12-12）+ `lean/ComparatorChallenges/*.lean` 8 个文件实取（2026-12-15 重钉，内容零变化）  
飞书行：`recvwuSTYb28w0`（AI理论→密码/物理/材料/网络应用雷达）  
性质：**形式化差距（逐条量化）** + **一条先落的定量差距（门数下界）**  
复跑脚本：[`repro/family379-gap/`](../repro/family379-gap/README.md)（离线，12 项检查，`G1..G12`）

---

## 一、一句话结论

> 族 379 的 7 条自述缺口不是同一种东西：**1 条缺结构（除法/开方整条没有）、3 条缺输入引理（含本轮先落的门数下界）、2 条只缺显式率、1 条只缺常数的显式界**。
> 本轮把 `⌈n^{9/4}/2⌉` 这条拆到可判红：形式化侧只给「门数 ≥ ½·张量秩」，
> 落到具体门数还差 **rank⟨n,n,n⟩ ≥ n^{9/4}** 这条输入引理，而 Comparator 表层**连「非标量门」的计数装置都没有**（`Gate` 无除法构造子，`cost` 把加减乘都记 1）。
> 同一条结论在**族 107** 里也出现过（`ω ≤ 9/4` over ℂ）：按陈述强度去重后**只计一次**，主条目归族 379。

---

## 二、取件与锚点：14 行全部落地

8 个 `ComparatorChallenges/*.lean` 实取（字节与 sha256 见 `comparator/manifest.json`，`ref_sha=0a7d702`；2026-12-15 重钉，逐字节未变），
14 个锚点逐个解析到文件行列，并核对锚点区间内确实有该声明（`G3`）：

| # | Comparator 行（截断） | 锚点 | 区间内实测声明 | 性质 |
|---|---|---|---|---|
| 1 | Strict inclusions VF⊂VBP⊂VP⊂VNP over every field | `ArithmeticHierarchy.lean#L209-L211` | `strict_inclusions` | 陈述 + `sorry` |
| 2 | Separation of exact VP and VNP | `VPVNP.lean#L51-L54` | `vp_ne_vnp` | 陈述 + `sorry` |
| 3 | Forward/inverse transforms, upper+lower bounds | `ExactFourier.lean#L232-L245` | `fourierComplexity`（`FourierComplexityTheorem` 在 L232） | 陈述 + `sorry` |
| 4 | Batched transforms, upper+lower bounds | `ExactFourier.lean#L294-L310` | `batchedFourierComplexity` | 陈述 + `sorry` |
| 5 | Subsequential savings for exact complex DFT | `ExactFourier.lean#L51-L57` | `main_theorem` | 陈述 + `sorry` |
| 6 | Uniform exact DFT and convolution | `UniformFourier.lean#L317-L330` | `transform_main`（L330 另有 `convolution_main`） | 陈述 + `sorry` |
| 7 | Earlier deterministic integer multiplication | `NearSquareRootMultiplication.lean#L130-L151` | `sub_nlogn_integer_multiplication` | 陈述 + `sorry` |
| 8 | Uniform integer multiplication, exponent 1/2+o(1) | `NearSquareRootMultiplication.lean#L105-L123` | `uniformIntegerMultiplication` | 陈述 + `sorry` |
| 9 | Multitape lower bound under Weak ETH | `MultitapeWeakETH.lean#L371-L382` | `main_of_weakETH` | 陈述 + `sorry` |
| 10 | Optimal logarithmic exponent under Weak ETH | `MultitapeWeakETH.lean#L387-L401` | `optimal_exponent_of_weakETH` | 陈述 + `sorry` |
| 11 | Exact square matrix multiplication exponent | `MatrixExponent.lean#L106-L107` | `square_exponent` | 陈述 + `sorry` |
| 12 | Dual exponent | `MatrixExponent.lean#L110-L118` | `dual_exponent` | 陈述 + `sorry` |
| 13 | Rectangular exponent formula | `MatrixExponent.lean#L121-L131` | `rectangular_exponent` | 陈述 + `sorry` |
| 14 | Fixed-base bound for an r-petal sunflower | `Sunflower.lean#L13-L17` | `erdosRadoSunflower` | 陈述 + `sorry` |

**这张表的用途是定性质，不是定真假**：8 个文件**每一个都含 `sorry`**（`G5`），
`MatrixExponent.lean` 恰 3 处、`ExactFourier.lean` 3 处、`UniformFourier.lean` 2 处、`MultitapeWeakETH.lean` 2 处。
即 Comparator 面是**陈述面**，证明体在别处；本卡没有取证明体，也没有编译。

---

## 三、7 条自述缺口逐条表（主产物）

`paper` 列为 `CONTENTS.md` 族 379 各手稿段原文（`evidence/contents-379.txt`），`lean` 列为 `lean/docs/379.md` 原文：

| 缺口 | 论文侧定量 | Lean 侧替代 | 类型 | 判定 |
|---|---|---|---|---|
| **G-01** 无限维实 Hilbert 推广 | 下标空间维数 d→∞ | 「Euclidean space of any finite dimension」+ 有限维凸图上的归一化 mean width | 参数域 | missing |
| **G-02** n×n 网格下界 | `n^{Ω((log n)^{1/12})}` | 「rules out polynomial-size degree-component border circuits」 | 显式率 | rate-only |
| **G-03** 只逼近次数 N 系数的下界 | `exp(c(log N)^2/(log log N)^2)` | 「exceeds n^C for every fixed C≥1」 | 量词形状 | rate-only |
| **G-04** J≥1 独立乘积下界 | `Ω(Jn√log n)`，J=1 也未证 | 只有上界 `O_ε(n(1+log n)^{1/2+ε})` | 上界覆盖/下界缺 | partial |
| **G-05** 整除与整数平方根 | 上界 + Weak ETH 条件下界 | 无（doc 整数段四行全是乘法） | 整条缺失 | missing |
| **G-06** 每边长 n 的门数下界 | `⌈n^{9/4}/2⌉` 个非标量乘/除门 | 「门数 ≥ ½·张量秩 over algebraic closure」 | 缺输入引理 + 缺计数装置 | missing |
| **G-07** 向日葵阈值 | `B_r^k`，`log B_r=O((log r)^4(log log 2r)^{5/2})` | 「∃C_r，>C_r^k 即含 r-花瓣」 | 存在性常数 | partial |

计数：**3 missing / 2 rate-only / 2 partial**。三条读数：

1. **G-04 的上界只差常数**：`(1+log n)^{1/2+ε}` 与 `(log n)^{1/2+o(1)}` 相差 ≤ `2^{1/2+ε}`，算覆盖；缺的是下界，且表面第 3/4 行是**变换**的界，不是**形式多项式乘法**的界，不能互替。
2. **G-03 是量词问题不是率问题**：`∀C ∃N₀` 已蕴含「不是多项式」，但蕴含不出闭式超多项式率；要把 C 与阈值的关系显式化。
3. **G-06 是唯一一条「拆开就能写下来」的**：形式化侧已经有一条不等式垫底（门数 ≥ ½·秩），差的是一条输入引理与一套计数装置——见下一节。

---

## 四、先落的一条：`⌈n^{9/4}/2⌉` 门数下界

### 4.1 三方对照

| 面 | 原文 |
|---|---|
| `CONTENTS.md`（手稿段） | “For each $`n\ge2`$, a formal arithmetic circuit multiplying two $`n\times n`$ matrices needs at least $`n^{9/4}/2`$ multiplication or division gates.” |
| `lean/docs/379.md`（形式化范围） | “The paper’s lower bound of `$\lceil n^{9/4}/2\rceil$` on the number of nonscalar multiplication or division gates at each side length `$n\ge2$` remains unformalized.” |
| `lean/ComparatorChallenges/MatrixExponent.lean` | 只有 `square_exponent`（`formalOmega F 1 1 1 = 9/4`）、`dual_exponent`、`rectangular_exponent` 三条陈述，**没有门数陈述** |

论文写 `n^{9/4}/2`、doc 写 `⌈n^{9/4}/2⌉`：这是**文档口径差**，不是矛盾——n 为奇数时 `n^{9/4}` 非整数，加取整才可作门数。
`G6` 逐 n 复核取整自洽（`exact ≤ ⌈exact⌉ < exact+1`，n=2..2048 全部成立），并顺带验了不撞朴素上界 `n^3`。

### 4.2 代码层的三个事实（`G8` 可判红）

1. `Gate` 的构造子恰是 `{constant, input, add, sub, mul}`——**没有除法**。doc 那句「allowing division preserves the square exponent」不在表层。
2. `Gate.cost` 把 `add / sub / mul` 都记 `1`，`constant / input` 记 `0`——**没有「非标量」概念**，因而「非标量乘除门数」在现有装置里**无法表述**。
3. `MatrixExponent.lean` 全文无 `rank`、无 `nonscalar` 字样——doc 里那句「≥ ½·张量秩」也不在表层，它在证明模块里。

### 4.3 缺的是哪条引理

形式化侧垫底的不等式是

```text
(# multiplication-or-division gates) ≥ ½ · tensorRank(⟨n,n,n⟩) over algebraic closure of F
```

要得到 `⌈n^{9/4}/2⌉`，需要 **`tensorRank(⟨n,n,n⟩) ≥ n^{9/4}`**。
这条在取件的 8 个文件与 `lean/docs/379.md` 里**都没有出现**，doc 也没说它由哪条引理得到——这就是「差距」的具体位置：不是常数改写，是**缺一条输入**。

### 4.4 数值：这条界从哪一段开始是新的

`G7` 实算（`1.5n² = ½·(3n²)`，经典秩下界 `3n²−o(n²)` 只作对照，本卡未复算其证明）：

| n | `n^{9/4}/2` | `⌈n^{9/4}/2⌉` | `1.5n²` | `n³`（朴素电路） | 已被 3n² 蕴含？ |
|---|---|---|---|---|---|
| 2 | 2.38 | 3 | 6.0 | 8 | 是 |
| 16 | 256.0 | 256 | 384.0 | 4096 | 是 |
| 64 | 5792.6 | 5793 | 6144.0 | 262144 | 是 |
| 81 | 9841.5 | 9842 | 9841.5 | 531441 | 是（恰等） |
| 82 | 10117.0 | 10117 | 10086.0 | 551368 | **否** |
| 256 | 131072.0 | 131072 | 98304.0 | 16777216 | **否** |
| 1024 | 2965820.8 | 2965821 | 1572864.0 | 1073741824 | **否** |

闭式：`n^{9/4}/2 > 1.5n² ⟺ n^{1/4} > 3 ⟺ n > 81`。
所以**相对经典 `3n²` 秩下界，这条门数界只在 n ≥ 82 是新内容**；n ≤ 81 段是既有秩下界的推论。
这不是否定上游，只是把「新在哪」量出来——引用这条界时必须带 `n ≥ 82` 才不虚。

### 4.5 可提交的陈述草案（未编译，仅形态）

```lean
/-- 非标量乘/除门的下界：每边长 n≥2 处至少 ⌈n^{9/4}/2⌉。 -/
theorem nonscalar_gates_at_least (F : Type*) [Field F] (n : ℕ) (hn : 2 ≤ n)
    (P : MatrixAlgorithm F n n n) (hP : FormalCorrect P) :
    ⌈(n : ℝ) ^ ((9 : ℝ) / 4) / 2⌉₊ ≤ nonscalarCost P := by
  sorry
```

要让它可证，先补两件：`nonscalarCost`（只数乘除、不数加减的计数装置）与 `tensorRank_ge`（`rank ⟨n,n,n⟩ ≥ n^{9/4}`）。

---

## 五、计数口径（族 107 / 109 / 130 / 379）

### 5.1 两条族级陈述

| 族 | 陈述（`CONTENTS.md` 原文摘） |
|---|---|
| 107 | “Proves `$\omega\le9/4$` over ℂ … Further square bounds give ω < 2.258 outside finitely many positive characteristics and ω < 2.371054886006746 over every fixed field.” |
| 379 | “The square matrix multiplication exponent is `$`9/4`$` over every field.” |

### 5.2 蕴含是数值可判的（`G9`）

族 379 的矩形指数公式在本轮被独立复算（照 `rectangular_exponent` 的写法实现），据此：

| 107 的子结论 | 379 侧的对应读数 | 结果 |
|---|---|---|
| `ω ≤ 9/4` over ℂ | `ω = 9/4` over **every** field（等式，且域更大） | 蕴含，且更强 |
| `ω < 2.258`（除有限多正特征） | `9/4 = 2.25 < 2.258` | 蕴含 |
| `ω < 2.371054886006746` over every fixed field | `2.25 < 2.371054886006746` | 蕴含 |
| `α > 0.465`（char 0） | `α(F) = 1/2`；公式 `ω(1,1,1/2)=2` 恰成立，`ω(1,1,0.51)>2` | 蕴含 |
| `ω(1,0.709,1) < 2.092` | 公式算得 `2.0616093088857546` | 蕴含 |

### 5.3 规则（已写入 `docs/pipeline.md` 2.1）

1. **计数单位是「结论」不是「族」**：同一断言被多族陈述时只计一次，**主条目取最新且最强的一族**（当前方形 ω：主条目 379，107 标 `superseded-by:379`），**不重复计数**。
2. **旧族保留未被蕴含的独有子结论**；判定只看陈述本身（域、等式/不等式、量词），不看族号先后；数值上更弱的界视为被蕴含。
3. **证据等级不继承**：107 是已发表论文的界，379 目前只有「陈述 + `sorry`」；合并计数时每条结论挂自己的证据等级，主条目**不**借用旧族的证据强度。

结论：`ω` 系列在雷达里**只算 1 条**，不再是「107 一条 + 379 一条」两条。

（2026-12-07 巡检轮扩面：本节原只写 107/379 一对，现按附 D 的共管判据扩到 107/109/130 三对，
并落成机器可读索引 [`radar/conclusion-index.json`](../radar/conclusion-index.json)；`docs/pipeline.md` 2.1.1 增第 4 条。）

---

## 六、边界声明（必随结论同读）

1. 本轮**未编译 Lean、未跑 Comparator、未读任何 `paper.pdf`**。所有 Lean 侧判断来自**源码文本**（声明名、构造子、`cost` 分支、锚点行号），不是 kernel check。
2. 「Comparator 面是陈述面」的依据是 8 个文件各有 ≥1 处 `sorry`；**不能**推出证明体不存在——证明体在 `lean/OAI/**`，本轮未取。
3. G-01/G-02/G-04/G-05/G-07 的判定范围是**本轮取件的 8 个文件 + `lean/docs/379.md`**；上游其它模块若另有陈述，本轮看不到，故按「取件范围内未发现」记账。
4. `3n²−o(n²)` 秩下界是**外部文献输入**，本卡只作对照，未复算其证明；4.4 的「n ≥ 82 才是新内容」依赖这条对照，不依赖它的正确性以外的任何本仓结论。
5. 5.2 的蕴含是**陈述层面**的：前提是族 379 的陈述**成立**。本卡不判断 379 是否成立，也不判断 107 与 379 谁先发表。
6. 原取件按 `main` 解析、未用 sha 固定（`manifest.json` 的 `caveat` 已写明），当时读到的 HEAD 是 `3344da5`；2026-12-15 已按 sha `0a7d702` 重钉，**8 个文件逐字节未变**（`manifest.json` 的 `content_changed_since_previous_pin` 为空）。同次取到的 `CONTENTS.md` sha256 与 11-28 快照回执一致（`568e79e5…`）。

---

## 七、下一轮

1. 按 4.5 的形态提两件东西：`nonscalarCost` 计数装置 + `rank ⟨n,n,n⟩ ≥ n^{9/4}` 输入引理；先只提陈述，不追求证。
2. 逐 `Comparable` 复核 G-02 的率：看 `VPVNP` 的证明模块里是否已有 `(log n)^{1/12}` 的痕迹，避免把「缺率」误记成「缺结论」。
3. 把 5.3 的第 2 条规则套到其余重叠族（191/266 之类已有「一结论多族号」的候选），看是否还有第二处需要标 `superseded-by`。
4. 不动 `monitor-upstream.py` 的族号抽取（上一轮已记 C6），本轮不重复。

---

## 附 A · 跨族共管普查（2026-12-05 复核轮补记）

本卡 §5.3 的口径是**族级**的（哪条结论归谁）。附 A 给的是**手册级**的落地：哪几篇稿件、哪几个 Comparator 挑战文件被多个族共用，以及重复引用里有多少其实是「同一份文档内部重复引用」，根本不是跨族重复。
普查范围：上游 `openai/math` @ `3344da5` 的全部 **248** 个 `lean/docs/*.md`（有形式化 scope 文档的族）。工具：[`repro/family379-gap/dedup-census.py`](../repro/family379-gap/README.md)。

| 键 | 引用数（表格行） | 去重后 | 重复 | 其中跨族 | 其中同文档内重复 |
|---|---|---|---|---|---|
| 稿件（preprint 目录） | 358 | **354** | 4 | **4** | 0 |
| 语句（Comparator 挑战文件） | 463 | **424** | 39 | **5** | 34 |

**关键区分**：39 处「语句重复」里只有 **5 处是跨族共用**，其余 34 处是**同一份 scope 文档内多行指向同一个挑战文件**——例如 `docs/379.md` 用 `MatrixExponent.lean` 的三行区间分别承载方指数、对偶指数、矩形指数三条陈述。若不做这个区分，会把「一张表里的三行」误算成「三个族重复」。

**族 379 的共管面（手册级）**：

| 共管族 | 共用稿件 | 共用挑战文件 | 读法 |
|---|---|---|---|
| **107** | `The-matrix-multiplication-exponent-is-nine-fourths-…`、`Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-…` | `MatrixExponent` | 族 107 题名是「exponent **at most** 9/4」（上界），族 379 是「exponent **is** nine fourths」（上下界齐）：**同键不同强度**，归并时按 §5.3 第 2 条判蕴含，但旧族的独有子结论要留 |
| **109** | `The-logarithmic-exponent-of-integer-multiplication-on-tapes-…` | `MultitapeWeakETH`、`NearSquareRootMultiplication` | 族 109 原为「Integer multiplication below n log n」，族 379 把它推进到 `(log n)^{1/2+o(1)}` 与 Weak ETH 下的下界 |
| **130** | `The-logarithmic-exponent-of-finite-Fourier-transforms-…` | `ExactFourier`、`UniformFourier` | 族 130 原为「Exact Fourier transforms below n log n」，族 379 推进到 `(log n)^{1/2+o(1)}` |
| **379 自有** | `Paths-trees-and-grids-separate-Valiants-hierarchy-…`、`Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-…`、`An-exponential-bound-for-sunflowers-…` | `ArithmeticHierarchy`、`VPVNP`、`Sunflower` | 净新增 3 稿 3 键 |

即：族 379 的 7 篇稿件 = 自有 3 + 与 107 共管 2 + 与 109 共管 1 + 与 130 共管 1；8 个挑战键 = 自有 3 + 共管 5。**§5.3 的口径因此不止适用于 107 一对**，而应写成「凡共用 scope 文档所列挑战文件的两族，按结论归并」。

## 附 B · 论文侧锚点补到页级（独立复核 G-06）

本卡 §4.1 的论文侧引文来自 `CONTENTS.md`（手稿段）。附 B 用另一条通路复核：**取 `paper.pdf` 本体**（111 页，sha256 `ddde9ab7…`，同一钉版），逐页抽文定位。工具：[`repro/family379-gap/find-claim.py`](../repro/family379-gap/README.md)。

| 锚点 | 页 | 原文（抽文） |
|---|---|---|
| 摘要（非取整式） | p.1 | “For each n ≥2, a formal arithmetic circuit multiplying two n × n matrices needs at least n^9/4/2 multiplication or division gates.” |
| 摘要（取整式） | p.1 | “…requires at least ⌈n^9/4/2⌉ multiplication or division gates, **even if linear operations are free**.” |
| Theorem 1.1 | p.1 | “Over every field F, the exponent of square matrix multiplication is ω_F = 9/4. Here ω_F is the infimum of the real numbers s for which two n × n matrices can be multiplied in O_{F,s}(n^s) scalar operations.” |
| Corollary 1.2 | p.2 | “For every n ≥2 and every field F, the geometric border rank of T_n is at least n^9/4 … Every formal arithmetic circuit over F for this product has at least ⌈n^9/4/2⌉ nonscalar multiplication or division gates. In particular, an exact bilinear algorithm at side n uses at least ⌈n^9/4⌉ products. The factor of two for general circuits comes from extracting the bilinear part of a gate.” |
| Lemma 2.4 | p.2（引用于 p.9） | 一个乘/除门至多引入两个线性型乘积；p.9 “gives the claimed lower bound of ⌈n^9/4/2⌉ on the number of gates” |

**与 G-06 结论一致**：论文侧的链条确为「Lemma 2.4（门 ≥ ½·秩）+ 秩 ≥ n^9/4（逐点）⇒ ⌈n^9/4/2⌉」。附 B 另补两点原文级依据：

1. **量词层的落差**：论文的 ω_F 与 Lean 的 `formalOmega` 是**同一种** ε-余量定义（Lemma：`∀ε>0 ∃C ∀N ≥1 ∃P, cost(P) ≤ C·N^{τ+ε}`，取下确界）——所以 Theorem 1.1 本身是**真对上了**；但 Corollary 1.2 是「∀n ≥ 2 的精确整数界」，**ε-余量的指数陈述推不出**它。差距不在「指数算错」，而在「逐点常数没有形式化」。
2. **计门口径**：论文的 Corollary 1.2 明写「nonscalar multiplication or division gates」且线性运算免费；而 `Gate.cost` 把 add/sub/mul 一律记 1（`find-claim.py` 实测），故 `cost` 是**总门数**。方向上「总门数下界 ⇒ 乘/除门数下界」可用，但 Lean 侧既无「只数乘/除」的口径，也无逐点常数。

另有一条口径差值得记：论文 p.1 摘要写 `n^9/4/2`，p.1 正文与 `lean/docs/379.md` 写 `⌈n^9/4/2⌉`；n 为奇数时 `n^9/4` 非整数，加取整才可作门数——与本卡 §4.1 的判断一致。

## 附 C · 本轮修掉的一个平台坑（G4 在 Windows 恒红）

**症状**：本卡发布后，在 Windows 工作区跑 `pytest repro/family379-gap` 必红——`G4: ArithmeticHierarchy.lean sha256; … bytes`，8 个文件全红；而 GitHub CI（Linux）全绿。

**原因**：`core.autocrlf=true` 时 Windows 检出是 CRLF、Linux 检出是 LF；`check_manifest` 直接哈希**检出字节**并比 `os.path.getsize`，与 manifest 里上游的 LF 字节逐一对不上。与仓内 `radar/index.json` 踩过的坑同型（commit `33a5f47`：hash the card's text, not the checkout's bytes）。

**对策**：`G4` 改为先做 CRLF/CR → LF 归一，再取归一后的文本算 sha256 与字节数；新增 `normalized_bytes()`，并在本附注留此条，供下次换机复现时省一轮排查。

## 附 D · 共管面升级为「族→结论→主张族→被蕴含族」机器可读索引（2026-12-07 巡检轮）

附 A 是**普查读数**（哪些族共用哪些稿件与挑战文件），本附注把它落成**可复跑的门禁**：口径从「107 一对」扩到 109/130，并给出可判红的判据。

**一、钉版证据（新）**。`repro/family379-gap/evidence/scope/{107,109,130,379}.md` —— 上游 `openai/math` @ `3344da5`（2026-11-25）的四份 scope 文档，
由 `repro/family379-gap/fetch-scope-docs.py` 按 40 位 sha 取件并记 sha256（`--check` 离线复核，不触网）。附 A 当时读的是 `CONTENTS.md` 的族级描述，本附注读的是**族自己的 scope 文档**。

**二、一条新读数：共管已是「同一 Lean 陈述」级**。在钉版 sha 上，107/109/130 的 scope 文档都已被上游更新到 2026-11 的新稿，
它们与 379 引用**完全相同**的 Comparator 锚点：107 共用 `MatrixExponent.lean` 的 3 个区间、109 共用 `NearSquareRootMultiplication.lean` 与 `MultitapeWeakETH.lean` 的 4 个区间、
130 共用 `ExactFourier.lean`（3）与 `UniformFourier.lean`（1）共 4 个区间。即附 A 的「同键不同强度」在钉版上已变成**同一个 `theorem … := by sorry` 被两族共用**。
措辞层面用 token 覆盖率判定（`derive-conclusion-index.py`）：107 的 scope 文本被 379 的矩阵小节保留 0.982456（差额是 379 多写的 `ω_MM` 别名与「允许除法不改变指数」一段），
109 与 130 各为 1.0（逐段原样）；反向覆盖率 0.067 / 0.177 / 0.145 远低于 0.95 ⇒ 蕴含方向由文本定，不是由族号先后定。

**三、机器可读索引**。[`radar/conclusion-index.json`](../radar/conclusion-index.json)：7 条结论，每条给「主张族 / 被蕴含族 / 共用锚点 / 共用稿件 /
被蕴含族的独有稿件处置 / 判据 / 证据等级 / 边界声明」，并附 `overlap` 快照（派生值）。门禁 `tools/check_conclusion_index.py` 离线校验九件事：
证据钉版未漂、锚点确为 `sorry` 陈述面、共管双方引同一区间、主张族语料覆盖率 ≥ 0.95 且反向 < 0.95、主张族全部锚点恰被一条结论认领且不重复、
旧族独有稿件逐条有处置、归并子结论挂得上稿件且有数值复核、快照与重新派生一致。`--self-demo` 六种改坏方式（抢锚点、伪覆盖率、双重认领、漏处置、重复计数、
反向蕴含）全部判红。

**四、口径落定**。`docs/pipeline.md` 2.1.1 增第 4 条共管判据（共用同一 scope 文档所列挑战文件且行号区间相同即共管），并把适用面从 107 一对扩到 107/109/130。
107 的独有子结论仍按 §5.2 的 `G9` 逐条数值复核保留（`ω<2.258`、`ω<2.371054886006746`、`α>0.465`、`ω(1,0.709,1)<2.092`），不因共管而消失。

**边界**：本附注只做**陈述面**的归并，未编译 Lean、未读 `paper.pdf`；共管判据依赖上游 scope 文档的写法，上游改写措辞即需重取（`fetch-scope-docs.py` 与门禁会判红）。

## 附 E · 全库普查：共管恰好 3 对，没有第四对（2026-12-08 巡检轮）

附 D 的共管判据本是写给族 379 的；本轮把它套到**上游全库**，问一句「还有没有别的共管族」。

**一、证据扩到全库**。`repro/family379-gap/evidence/scope/` 现存上游 `openai/math` @ `3344da5` 的**全部 248 份** scope 文档（382 KB），
由 `fetch-scope-docs.py` 取件并逐份核对上游 blob 的字节数与 git blob sha1（248/248 吻合）；取件通道换成 git 协议（raw / jsDelivr 本轮全程超时，
contents API 限 60 次/时取不动全库），并用 `core.autocrlf=false` 取原始字节——本机 `core.autocrlf=true` 会把 LF 检出成 CRLF，
若不归一，248 份的 blob sha1 会全不匹配。

**二、普查读数**（语句键 = 挑战文件 + 行号区间，稿件键 = preprint 目录）：

| 项 | 读数 |
|---|---|
| scope 文档 | 248 |
| 稿件键 | 358 次引用 → 354 个去重，其中 **4 个跨族共用** |
| 语句键 | 453 次引用 → 442 个去重，其中 **11 个跨族共用** |
| 共管族对 | **3 对**：107+379、109+379、130+379 |

即：**没有第四对**。11 个跨族共用的语句区间全部落在族 379 的 5 个挑战文件上（3 + 4 + 4），4 个跨族共用稿件亦全是族 379 的。
这与 12-05 的普查不矛盾：那次按「挑战**文件名**」去重（得 5 个跨族共用文件），本次按「文件 + 行号区间」三元组（得 11 个共用区间）。

**三、可复跑的落点**。构建器 `repro/family379-gap/build-corpus-census.py`（确定性输出）→
`repro/family379-gap/data/corpus-overlap.json`；门禁 `tools/check_scope_census.py` 离线重建并与结论索引**互校**（索引记的对不对、普查找的对不对，
两头都查），`--self-demo` 五种改坏（植入第四对、虚报对数、漏一对、换一族、换钉版）分判据各自判红。

**四、结论与边界**。共管判据在本钉版上**已穷尽**：除族 379 的三对，全库再无跨族共用语句或稿件。
边界：仍只做**陈述面**（未编译 Lean、未读 `paper.pdf`）；钉版是 2026-11-25，上游若新增族或改写 scope 措辞，需重取（`fetch-scope-docs.py --index` 换 sha 后重建）。

## 附 F · 重钉到当前上游 + 锚点漂移复核（2026-12-15 巡检轮）

附 E 的钉版是 2026-11-25；上游此后一直在动。本轮做两件事：**把语料重钉到当前上游**，并**复核本卡的 14 条锚点是否还指同一处声明**。

**一、上游漂移实测**（`openai/math` main = `0a7d702`，2026-12-12）：

| 对象 | 结果 |
|---|---|
| scope 文档 | 原 248 份**逐字节未变**（blob sha1 全同），**新增 4 份**：381 / 382 / 383 / 384 |
| Comparator 源 | 上游现有 455 个；本卡用的 8 个**逐字节未变**（**更正**：本表原写「全部已变」，那是假阳性——漂移探针拿上游的 *git blob sha1* 与本地清单的 *sha256* 相比，两种摘要本就不可能相等，于是 8 份全被判「已变」；实为 8/8 的 sha256 与 blob sha1 双对，零变化。见附 G） |
| 结论 | 语料近乎仍现行；**行号锚点有漂移风险**，故须单独复核 |

**二、重钉**：`fetch-scope-docs.py --sync --ref 0a7d702` —— 248 份保留（逐份核 blob sha1）、补取 4 份、**0 份漂移**，语料升到 **252 份**，清单改钉 `0a7d702`。
重跑普查（`build-corpus-census.py`）：稿件键 376→372（4 个跨族共用）、语句键 497→486（11 个跨族共用）、**共管仍恰好 3 对**。
新增的四族（381 四球面与光滑 Poincaré猜想、382 算术张量几何与超越数、383 丢番图问题、384 Dedekind zeta 的扩展 RH）与任何族都不共用语句键或稿件。

**三、锚点漂移复核**（新脚本 `repro/family379-gap/check-anchor-drift.py`）：把 8 个 Comparator 源取到 `0a7d702`，逐条比对 14 条锚点——
**14/14 仍指同一处声明**（同文件、同行号区间、同声明名）。脚本能分三种情形：`same` / `moved`（声明还在但行号变了）/ `gone-upstream`，
并在声明名上同时接受命名空间限定写法（`theorem Foo.bar` 与 `bar` 等价，与 `G3` 同约定——首次跑时正是这一条把
`NearSquareRootMultiplication.lean#L130-L151` 误报为「不在钉版里」）。

**四、边界**。本轮只动**语料与校验**，未改任何结论：本卡的 14 条锚点与 7 条结论一字未动。仍只做**陈述面**（未编译 Lean、未读 `paper.pdf`）。
（**更正**：本附表末原写「语料与 Comparator 分属两个 sha，若要重钉属另一件事」——2026-12-15 第二轮已把 Comparator 重钉到 `0a7d702`，见附 G。）

## 附 G · Comparator 重钉到 `0a7d702`：内容零变化 + 一处假漂移的更正（2026-12-15 第二轮）

附 F 留了一个尾巴：Comparator 源要不要重钉、锚点会不会漂。本轮把它做完，**并更正附 F 里的一处错判**。

**一、更正：8 个 Comparator 源并未变**。附 F 写「全部已变」——**这是错的**。逐份复核（sha256 与 git blob sha1 双对）：

| 文件 | 钉版 3344da5 | 当前上游 0a7d702 | 判定 |
|---|---|---|---|
| 8 个 `ComparatorChallenges/*.lean` | 7947/11929/4504/14660/5662/616/13003/2460 B | 同 | **逐字节相同，零变化** |

**错因**：附 F 的漂移探针把上游 contents API 的 *git blob sha1* 与本地清单里的 *sha256* 相比——两种摘要本就不可能相等，8 份遂全被判「已变」。
摘要须**同类相比**：sha256 对 sha256，blob sha1 对 blob sha1。已固化进 `fetch-comparator.py --verify`（两种摘要各比各的，并同时核对 API 公布的 blob sha1）。

**二、重钉**：`fetch-comparator.py --ref 0a7d702` —— 8 份重取并重写清单，`ref_sha` 改钉 `0a7d702`、`fetched_at` 记本次时刻、
`content_changed_since_previous_pin` 为**空**（即：这一钉与上一钉字节相同，只是把「取自哪一钉」记准了）。
复算：`check-gap.py` **12/12 PASS**（G1 逐字句、G2/G3 的 14 条锚点、G4 清单字节与 sha256、G5 陈述面全在）；
`check_conclusion_index.py` PASS（14 条锚点的声明名仍在原行区间上）；`check-anchor-drift.py` 仍 `drifted: 0`。

**三、现状**：本卡的语料（252 份 scope 文档）与 Comparator 源（8 个）**同钉于 `0a7d702`（2026-12-12）**，且两者都经双摘要核对与上游一致；
锚点与结论未动一字。

**四、边界**：仍只做**陈述面**（未编译 Lean、未读 `paper.pdf`）；`--verify` 只验字节，不判断上游内容对错。
