# 補題一覧

「関数」の列は各関数の定義域と値域。「結論」は (f, g, h) が方程式を満たすときに f がとりうる形。A は加法的関数（K001）。

| ID | 方程式 | 関数 | 結論 | 状態 | 依存 |
|---|---|---|---|---|---|
| L001 | f(xy + g(x)) = x f(y) + h(x)（x ≠ 0） | f, g, h: ℝ → ℝ | f(x) = ax + b、h(x) = a g(x) + b(1 − x) | reviewed | — |
| L002 | f(f(x)f(y) + g(x)) = y f(x) + h(x) | f, g, h: ℝ → ℝ | f(x) = 0、h(x) = 0、または f(x) = ax + b、h(x) = ab f(x) + a g(x) + b（a = ±1） | reviewed | L004 |
| L003 | f(f(xy) + g(x)) = y f(x) + h(x) | f, g, h: ℝ → ℝ | f(x) = 0、h(x) = 0、または f(x) = x、h(x) = g(x) | reviewed | — |
| L004 | f(c f(x)f(y) + g(x)) = d y f(x) + h(x)（c, d ≠ 0） | f, g, h: ℝ → ℝ | f(x) = 0、h(x) = 0、または f(x) = ax + b、h(x) = abc f(x) + a g(x) + b（a² = d/c。d/c < 0 なら f(x) = 0 だけ） | reviewed | L001 |
| L005 | f(x + xy) = f(x) + g(x)h(y) | f, g, h: ℝ⁺ → ℝ⁺ | f(x) = ax^b + c、g(x) = dx^b、h(x) = (a/d)((1 + x)^b − 1)（a, b, d > 0、c ≥ 0） | reviewed | — |
| L006 | f(xy + g(x)) = m(x) f(y) + h(x)（x ≠ 0） | f, g, h: ℝ → ℝ、m: ℝ \ {0} → ℝ は m(xy) = m(x)m(y) | f(x) = a·m̄(x − c) + b（m̄(0) = 0）。m が恒等写像でなければ h(x) = b(1 − m(x))、さらに f が定数でなければ g(x) = c(1 − x) | reviewed | K007 |
| L007 | f(x + y g(x)) = f(x) + h(y) | f, g, h: ℝ⁺ → ℝ⁺ | f(x) = ax + b、g(x) = c、h(x) = acx（a, c > 0、b ≥ 0）、または f(x) = a log(x + b) + c、g(x) = d(x + b)、h(x) = a log(1 + dx)（a, b, d > 0、a log b + c ≥ 0） | reviewed | L005 |
| L008 | f(xy + g(x)) = m(x) f(y) + h(x)（x > 0） | f, g, h: ℝ → ℝ、m: ℝ⁺ → ℝ は m(xy) = m(x)m(y) | f(x) = a·m(x − c) + b（x > c）、b（x = c）、d·m(c − x) + b（x < c）。m が恒等写像でないか f が1次式でなければ h(x) = b(1 − m(x))、f が1次式でなければ g(x) = c(1 − x) | reviewed | K001 |
| L009 | f(x + y) = f(x) + g(x)h(y) | f, g, h: ℝ⁺ → ℝ⁺ | f(x) = ax + b、g(x) = c、h(x) = (a/c)x（a, c > 0、b ≥ 0）、または f(x) = ae^{bx} + c、g(x) = de^{bx}、h(x) = (a/d)(e^{bx} − 1)（ab > 0、a + c ≥ 0、d > 0） | reviewed | L005 |
| L010 | f(x + xy) = f(x)h(y) + g(x) | f, g, h: ℝ⁺ → ℝ⁺ | f(x) = ax^b、g(x) = acx^b、h(x) = (1 + x)^b − c（a > 0、b ≥ 0、0 < c ≤ 1、b = 0 なら c < 1） | reviewed | — |
| L011 | f(xy + g(x)) = m(x) h(y) + i(x)（x ≠ 0） | f, g, h, i: ℝ → ℝ、m: ℝ \ {0} → ℝ は m(xy) = m(x)m(y)（恒等的に 0 でない） | f(x) = a·m̄(x − c) + b、h(x) = a·m̄(x − d) + e。m が恒等写像でなければ i(x) = b − e·m(x)、さらに f が定数でなければ g(x) = c − dx | reviewed | L006 |
| C012 | f(h(xy) + g(x)) = y f(x) + i(x) | f, g, h, i: ℝ → ℝ | 予想: f(x) = 0、i(x) = 0、または f(x) = ax、h(x) = x + b、i(x) = a g(x) + ab | conjecture | — |
| C013 | f(x + y) + f(xy) = f(x) + f(y) + f(x)f(y) | f: ℝ → ℝ | 予想: f(x) = 0 または f(x) = x | conjecture | — |
| C014 | f(x + f(y)) = f(x) + y | f: ℝ⁺ → ℝ⁺ | 予想: f(x) = x | conjecture | — |
| C015 | f(x f(y) + g(x)) = xy + h(x) | f, g, h: ℝ → ℝ | 予想: f(x) = ax + b、h(x) = abx + a g(x) + b（a = ±1） | conjecture | — |

## 既知の補題

| ID | 方程式 | 関数 | 結論 | 状態 | 依存 |
|---|---|---|---|---|---|
| K001 | f(x + y) = f(x) + f(y) | f: ℝ → ℝ | f(qx) = q f(x)（q ∈ ℚ）。単調、1点で連続、または区間で有界なら f(x) = ax | known | — |
| K002 | f(x + y) = f(x) f(y) | f: ℝ → ℝ | f(x) = 0 または f(x) = e^{A(x)} | known | K001 |
| K003 | f(xy) = f(x) + f(y) | f: ℝ⁺ → ℝ | f(x) = A(log x) | known | K001 |
| K004 | f(xy) = f(x) f(y) | f: ℝ⁺ → ℝ | f(x) = 0 または f(x) = e^{A(log x)} | known | K002 |
| K005 | f((x + y)/2) = (f(x) + f(y))/2 | f: ℝ → ℝ | f(x) = A(x) + a | known | K001 |
| K006 | f(x + y) = g(x) + h(y) | f, g, h: ℝ → ℝ | f(x) = A(x) + a + b、g(x) = A(x) + a、h(x) = A(x) + b | known | K001 |
| K007 | f(x + y) = f(x) + f(y)、f(xy) = f(x) f(y) | f: ℝ → ℝ | f(x) = 0 または f(x) = x | known | K001 |
| K008 | f(x + y) + f(x − y) = 2f(x) + 2f(y) | f: ℝ → ℝ | f(x) = B(x, x)（B は対称で各変数について加法的）。連続なら f(x) = ax² | known | K001 |
| K009 | f(x + y) + f(x − y) = 2f(x) f(y) | f: ℝ → ℝ（連続） | f(x) = 0、f(x) = cos(ax)、または f(x) = cosh(ax) | known | — |
| K010 | f(g(x) + y) = h(x) + f(y) | f, g, h: ℝ⁺ → ℝ⁺ | g(x)/h(x) は定数 | known | — |

## 帰着の地図

```
K001 ← K002 ← K004
K001 ← K003, K005, K006, K007, K008
K007 ← L006（④）
L001 ← L004 ← L002
L006 ⊃ L001（L006 の m(x) = x の場合が L001。証明もその場合は L001 と同じ）
L003（独立: 固定点論法）
L005 ↔ L007（内側の写像と外側の係数の役割を入れ替えた対。べき ↔ 1次・対数）
L006 ～ L008（拡大率が正の数だけの版。c の左右で係数が分かれる）
L005 ～ L009（L005 の加法版。「F(u + v) = F(u) + G(u)H(v)、u ∈ I」の親補題で両方を出せる見込み）
L005 ～ L010（右辺の和と積を入れ替えた対。ax^b + c ↔ 単項式 ax^b）
L006 ← L011（Pexider 版。x = 1 で h を消して L006 に帰着）
L003 ～ C012（内側の f を h に置き換えたもの）
K007 ～ C013（加法性と乗法性を1本の式にしたもの）
K010 ← C014（g = f、h = 恒等写像の場合）
L001 ← C015（全単射にして帰着する見込み。L004 と同じ型）
```

## 観察メモ（ツール由来、未証明）

- `f(x + y) = f(x) + g(x)h(y)`（ℝ⁺, G-rplus-pexider-4214f3）: F_p ではアフィンのみ。一方、実数の rigidity では f = t のまわりに t² 方向があり、実際に f = a e^{kt} + b も解になる（verify 済み）。F_p は指数関数を表せないので、このようにツール同士の結果がずれる。予想としては「f は a t + b か a e^{kt} + b」。
- `shift` テンプレートの scan（56件）で有望な候補が約20件。L001–L004 の仲間が多いが、`f(x f(y) + g(x)) = y f(x) + h(x)` などには F_7 で t⁵（= 1/t 型）の解が出る。（この scan の実行記録と `problems/gen-shift.json` は残っていない）
- **1/t 型の解の読み方（2026-11-28 訂正）**: 「実数では 1/t は 0 で定義できない」は不正確。t = 0 で 0 と置いた 1/t（F_p の t^{p−2} と同じもの）は、ℝ 上の本物の解になりうる（L006 の m = 1/x）。一方で、t^{p−2} が乗法的な対合（M(M(y)) = y）の一例として出ているだけのこともある（下の E1128a）。
- `f(x f(y) + g(x)) = y f(x) + h(x)`（ℝ, E1128a）: **強い補題ではない**。f が乗法的な対合（M(xz) = M(x)M(z), M(M(y)) = y, M(0) = 0）なら g = h = 0 で解になる（M(x M(y)) = M(x) y）。ℝ \ {0} の乗法的な対合には、t と 1/t のほかに、ハメル基底を使った病的なもの（log|t| の ℚ-線形な対合を経由するもの）がある。F_p では対合が t^k（k² ≡ 1 mod p−1）なので、p = 5, 7, 11 では t, 1/t だけが見える（p = 11 も Actions で確認: 定数・t・t⁹ のみ）。予測: p = 13 では t⁵, t⁷, t¹¹ も出る（k² ≡ 1 mod 12）。（反例は構成で示せるので refuted。p = 13 は GitHub Actions で budget 1e8 でも 340 分で打ち切られ、結論なし: run 46089219787）
- `f(xy + g(x)) = x f(y) + h(x)` を ℝ⁺→ℝ⁺ にしたもの（E1128c）と、h の引数を y にしたもの（E1128d）: どちらも F_p（p = 5, 7）で rigid-affine、rigidity は {1, t} の 2 次元。E1128c は L001 の証明（xy + g(x) が全実数を動くこと）がそのままでは使えないので、証明できれば L001 の定義域版になる。
- 重み m が乗法的でない `f(xy + g(x)) = m(x) f(y) + h(x)`（m = 2x, −x, x + 1）: F_p（p = 5, 7。2x と x + 1 は p = 11 でも）では only-constant。L006 の②で y の係数が m(x)m(z) と m(xz) でずれ、F(u + d) = λF(u) + μ（λ ≠ 1）の形が出るのが原因と思われる。
- **拡大率が x² の `f(x²y + g(x)) = x² f(y) + h(x)`（G-weighted-shift-2b1827）**: 予想 L008 にまとめた。F_p の全解が「c からの差が平方剰余か非剰余かで係数が分かれる」族と完全に一致（p = 5, 7）。
- **L003 に定数 c, d を入れた `f(c f(xy) + g(x)) = d y f(x) + h(x)`（X1129a: c = 2, d = 3、X1129b: c = 1, d = −1）**: F_p（p = 5, 7）で f は 0 と (d/c)x の2つだけ（rigid-affine）、rigidity は 0 次元。L004 と違って平方根が出ないので、d/c < 0 でも解が消えない。L003 の証明をそのまま c, d 付きでたどれば f(x) = (d/c)x、h(x) = (d/c)g(x) が出る見込みで、新しさは小さいので予想ファイルにはしていない。
- **4関数の対照例（2026-11-29）**: `f(h(x)f(y) + g(x)) = y f(x) + i(x)`（Y1129d）と `f(i(x)y + g(x)) = x f(y) + h(x)`（Y1129e）は F_p では rigid-power だが、**強い補題ではない**。Y1129d は h(x) = x とすると E1128a になり、乗法的な対合の病的解を含む（f(x) = 1/x、h(x) = x も解で verify 済み）。Y1129e は乗法的な全単射 M について f = M⁻¹、i = M が解（f(x) = x³、i(x) = x^{1/3} を verify 済み）。どちらも、未知関数が「拡大率」の位置に入ると乗法的な関数の自由度が残る、という型。
- **y の関数を足した L001**: `f(xy + g(x) + i(y)) = x f(y) + h(x)`（Y1129f）と `f(xy + g(x)) = x f(y) + h(x) + i(y)`（x ≠ 0、Y1129g）は、F_p（p = 5）で rigid-affine、rigidity は {1, x}。i は定数に決まり L001 に戻る見込み（i を x の1次式にすると verify で弾かれる）。p = 7 は Actions で実行中。
- **「式と定義域だけから強く決まる」候補（2026-11-29）**: `f(f(x)y + g(x)) = xy + h(x)`（Z1129b）は f(x) = ±x（1つの x だけで f が1次式に決まるので証明は易しい）。`f(x + g(y)) = g(x) + f(y)`（ℝ⁺、Z1129g）は F_p で f が1個だけ、verify で f(x) = x + b、g(x) = x + c（傾きが 1 に決まる）、rigidity は {1}。`f(x + g(y)) = f(x) + y`（ℝ⁺、Z1129d）は K010 から g(x) = cx、f(x) = x/c + b がすぐ出る。`f(f(xy) + g(x)) = y f(x) + h(x)` を ℝ⁺ にしたもの（Z1129f）は F_p で「1点だけ値が違う」関数が大量に出るが、ℝ⁺ を「0 以外」で近似したための見かけの解の疑い（未確認）。
