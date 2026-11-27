# 常数复算：arXiv:2611.00517（「工程静默」那一行）

上游：F. Dias, Y. Lima, *Limits and Constants of OpenAI's Claimed ETH Refutation*,
[arXiv:2611.00517v1](https://arxiv.org/abs/2611.00517v1)（2026-10-31，cs.CC）。
本目录只做一件事：把该注第 4 节 Table 1 的「一般界」那一行用标准库重算一遍，
给出「n≈10^32 才有加速」这句话的可执行证据。

## 复跑规程

```bash
python repro/eth-constants-2611.00517/recompute.py   # 退出码 0 = 三个 C 值、两行都对上
python -m pytest repro/eth-constants-2611.00517 -q   # 同一组检查，作为测试
```

零网络、零第三方包；只用 `decimal`（精度 60 位）。脚本不取上游任何文件，
上游数字（32.2 / 125.5 / 3517.4）硬编码在 `TABLE` 里作对照，容差 0.05（log10）。

## 复算对象（原文口径）

原文第 4 节：一般指数为 $C\,n\ln\ln n/\sqrt{\ln n}$，全部为自然对数；
它优于暴力 $2^n$ 当且仅当 $C\ln u<\sqrt u$（$u=\ln n$）。$\sqrt u-C\ln u$ 在
$u=4C^2$ 取极小、之后单调增，故 $C\ge2$ 时存在最后一个零点 $u_C$，
$n>e^{u_C}$ 之后才稳赢。有限密度那一行为 $C\,n/\sqrt{\ln n}<n\iff u>C^2$。

## 本机实测输出

```text
C=2   general u_C=74.1867 n>10^32.22 (table 32.2) | density n>10^1.74 (table 1.7)  [OK]
C=3   general u_C=288.9622 n>10^125.49 (table 125.5) | density n>10^3.91 (table 3.9)  [OK]
C=10  general u_C=8099.1191 n>10^3517.40 (table 3517.4) | density n>10^43.43 (table 43.4)  [OK]

at n=10^32: 2*ln ln n/sqrt(ln n) = 1.001826 * n  (must be > 1)
  OK: no speed-up at 10^32 (bound is 0.183% above 2^n)
C=1: min of sqrt(u)-ln(u) at u=4 is 0.613706 > 0 (no crossover)
RESULT: PASS (3/3 C values, both rows, tolerance 0.05 in log10)
```

读法：$n=10^{32}$ 处指数仍是 $1.0018\,n$，比暴力**慢** 0.18%，并不加速；
真正的交叉点在 $10^{32.22}$。所以「约 $10^{32}$」是数量级说法，不是「$10^{32}$ 已可用」。

## 边界声明（每次复核必带）

- **本机做的是**：对已发表的不等式做高精度求根与表格比对；把「$10^{32}$ 处仍无加速」算成数字。
- **本机没做**：没有重推 Theorem 1.1，没有核 Proposition 4.1 的 tensor-contraction 常数
  （$K_0\approx16077$、$r=64$、$\varepsilon=2^{-17}$ 那条链），没有跑该注的 E0/E5 实验，
  也没有判断该注对 OpenAI 预印本的「plain terms」读法是否即预印本自身主张。
- **不能推出的结论**：不能由本脚本推出 ETH 成立或不成立；它只说明该界在可写下的 $n$ 上不给加速。
- **环境**：Python 3.11.5 / Windows；`decimal` 60 位精度；无网络。

## 已知小差异

摘要写「$n\approx10^{32}$」「$10^{126}$」「$10^{3517}$」，Table 1 写 32.2 / 125.5 / 3517.4。
$10^{125.5}=3.2\times10^{125}$，摘要取整到 $10^{126}$；本脚本以 Table 1 为准并保留两位小数，
不替作者圆整。
