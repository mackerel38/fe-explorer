"""実数上の数値チェック。

verify   : 候補解 (f, g, h の式) が方程式を満たすか、値域条件を守るかをランダム点で確認
rigidity : 既知解のまわりで方程式を線形化し、「target をどれだけ動かせるか」の次元を測る
           （関数基底で張った有限次元の範囲での局所的な判定）

rigidity の読み方:
    基底を大きくしても target 方向の次元が一定 → 有限パラメータ族で決まっていそう
    基底とともに増える                           → target は自由度が大きい（強い補題ではない）
どちらも「正則な摂動」しか見ないので、病的解（ハメル基底など）は検出できない。
"""
from __future__ import annotations

import numpy as np

from .problem import Problem

NS = {
    "log": np.log, "exp": np.exp, "sqrt": np.sqrt, "abs": np.abs,
    "sin": np.sin, "cos": np.cos, "pi": np.pi, "e": np.e,
    "__builtins__": {},
}


def in_domain(dom: str, t):
    t = np.real(t)
    if dom == "R+":
        return t > 0
    if dom == "R*":
        return t != 0
    return np.isfinite(t)


def sample(dom: str, rng, n: int, spread: float = 1.5):
    if dom == "R+":
        return np.exp(rng.uniform(-spread, spread, n))
    if dom == "R*":
        return rng.choice([-1.0, 1.0], n) * np.exp(rng.uniform(-spread, spread, n))
    return rng.uniform(-2.0, 2.0, n)


def compile_fn(expr: str, params: dict | None = None):
    code = compile(expr, f"<fn:{expr}>", "eval")
    params = dict(params or {})

    def fn(t):
        with np.errstate(all="ignore"):
            out = eval(code, NS, {"t": t, **params})
        return out + 0 * t  # 定数式でも配列にする

    fn.expr = expr
    return fn


def guard(fn, dom: str):
    """定義域外の引数では nan を返すラッパ。"""
    def g(t):
        t = np.asarray(t)
        out = fn(t)
        return np.where(in_domain(dom, t), out, np.nan)
    return g


def sides(prob: Problem, fns: dict, X: dict):
    """左辺と右辺を別々に評価して (l, r) を返す（形は変数の個数にそろえる）。"""
    env = {**NS, **{u: guard(fns[u], prob.dom(u)) for u in prob.unknowns}, **X}
    with np.errstate(all="ignore"):
        l = eval(prob.lhs_code, env)
        r = eval(prob.rhs_code, env)
    n = len(next(iter(X.values())))
    return (np.broadcast_to(np.asarray(l), (n,)), np.broadcast_to(np.asarray(r), (n,)))


def residual(prob: Problem, fns: dict, X: dict):
    env = {**NS, **{u: guard(fns[u], prob.dom(u)) for u in prob.unknowns}, **X}
    with np.errstate(all="ignore"):
        l = eval(prob.lhs_code, env)
        r = eval(prob.rhs_code, env)
    n = len(next(iter(X.values())))
    return np.broadcast_to(np.asarray(l - r), (n,))


def verify(prob: Problem, exprs: dict[str, str], params: dict | None = None,
           n: int = 4000, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    fns = {u: compile_fn(exprs[u], params) for u in prob.unknowns}
    X = {v: sample(prob.domain, rng, n) for v in prob.vars}
    res = residual(prob, fns, X)
    ok = np.isfinite(res)
    # 値域チェック
    cod_viol = {}
    for u in prob.unknowns:
        t = sample(prob.dom(u), rng, n)
        vals = fns[u](t)
        good = in_domain(prob.cod(u), vals) & np.isfinite(vals)
        cod_viol[u] = float(1 - good.mean())
    max_res = float(np.max(np.abs(res[ok]))) if ok.any() else float("nan")
    return {
        "max_residual": max_res,
        "valid_fraction": float(ok.mean()),
        "codomain_violation": cod_viol,
        "ok": bool(ok.mean() > 0.5 and max_res < 1e-7
                   and all(v == 0 for v in cod_viol.values())),
    }


# ---------------- 線形化による剛性 ----------------

def basis(dom: str, size: str = "small") -> list[tuple[str, str]]:
    """(ラベル, t の式) のリスト。small ⊂ large になるようにしてある。"""
    if dom == "R+":
        ks = [-1, 0, 1, 2] if size == "small" else [-2, -1, 0, 1, 2, 3]
        lk = [0, 1] if size == "small" else [-1, 0, 1, 2]
        b = [(f"t^{k:g}", f"t**{k}") for k in ks]
        b += [(f"t^{k:g} log t", f"t**{k}*log(t)") for k in lk]
        if size != "small":
            b += [("(log t)^2", "log(t)**2"), ("t^0.5", "t**0.5"),
                  ("exp(t)", "exp(t)"), ("exp(-t)", "exp(-t)")]
        return b
    if dom == "R*":
        ks = [-1, 0, 1, 2] if size == "small" else [-3, -2, -1, 0, 1, 2, 3, 4]
        b = [(f"t^{k}", f"t**{k}") for k in ks] + [("log|t|", "log(abs(t))")]
        if size != "small":
            b += [("t log|t|", "t*log(abs(t))")]
        return b
    D = 4 if size == "small" else 7
    b = [(f"t^{d}", f"t**{d}") for d in range(D + 1)]
    if size != "small":
        b += [("exp(t)", "exp(t)"), ("exp(-t)", "exp(-t)")]
    return b


def _rref_rows(A, tol=1e-6):
    A = A.copy()
    rows, cols = A.shape
    r = 0
    piv = []
    for c in range(cols):
        if r >= rows:
            break
        i = r + np.argmax(np.abs(A[r:, c]))
        if abs(A[i, c]) < tol:
            continue
        A[[r, i]] = A[[i, r]]
        A[r] /= A[r, c]
        for j in range(rows):
            if j != r:
                A[j] -= A[j, c] * A[r]
        piv.append(c)
        r += 1
    return A[:r], piv


def pointwise_unknowns(prob: Problem) -> list[str]:
    """target 以外で、引数が常に変数そのもの（g(x), h(y) など）の未知関数。
    これらは格子点ごとの自由な値として厳密に消去できる（基底近似が要らない）。"""
    import ast
    tree = ast.parse(f"({prob.lhs}) - ({prob.rhs})", mode="eval")
    others = [u for u in prob.unknowns if u != prob.target]
    bad = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in others:
            a = node.args
            if not (len(a) == 1 and isinstance(a[0], ast.Name) and a[0].id in prob.vars):
                bad.add(node.func.id)
    return [u for u in others if u not in bad]


def rigidity(prob: Problem, exprs: dict[str, str], params: dict | None = None,
             size: str = "small", grid: int = 24, seed: int = 1, tol: float = 1e-12) -> dict:
    """既知解 exprs のまわりの無限小変形の空間を求め、各未知関数への射影次元を返す。

    変数は共通の格子 G（grid 点）から取る。pointwise な未知関数は格子点ごとの値を
    独立な未知数として扱い、それ以外（target を含む）は関数基底で摂動する。
    """
    rng = np.random.default_rng(seed)
    base = {u: compile_fn(exprs[u], params) for u in prob.unknowns}
    pw = set(pointwise_unknowns(prob))
    G = np.sort(sample(prob.domain, rng, grid, spread=2.0))
    mesh = np.meshgrid(*[G] * len(prob.vars), indexing="ij")
    X = {v: m.ravel().astype(complex) for v, m in zip(prob.vars, mesh)}
    h = 1e-30  # complex-step 微分（解析的な式なら機械精度）

    cols, refs, labels, owner = [], [], [], []

    def add(u, lab, pert_fn):
        pert = dict(base)
        pert[u] = pert_fn
        l, r = sides(prob, pert, X)
        dl, dr = np.imag(l) / h, np.imag(r) / h
        cols.append(dl - dr)
        refs.append(np.abs(dl) + np.abs(dr))   # 打ち消し合う前の大きさ（列が数値的に 0 かの判定用）
        labels.append(lab)
        owner.append(u)

    for u in prob.unknowns:
        f0 = base[u]
        if u in pw:
            for j, gj in enumerate(G):
                add(u, f"δ{u}(G[{j}])",
                    (lambda f0, gj: (lambda t: f0(t) + 1j * h * (np.real(t) == gj)))(f0, gj))
        else:
            for lab, bexpr in basis(prob.dom(u), size):
                bf = compile_fn(bexpr)
                add(u, lab, (lambda f0, bf: (lambda t: f0(t) + 1j * h * bf(t)))(f0, bf))

    J = np.array(cols).T
    Ref = np.array(refs).T
    good = np.all(np.isfinite(J), axis=1) & np.all(np.isfinite(Ref), axis=1)
    J, Ref = J[good], Ref[good]
    norms = np.linalg.norm(J, axis=0)
    # 方程式に効かない基底（例: f(xy)=x²f(y) での t²）の列は、左辺と右辺が打ち消し合って厳密には 0 だが、
    # 数値では丸め誤差が残る。これを正規化すると長さ 1 の雑音の列になり、本物の変形方向が消えてしまう。
    # 打ち消し前の大きさ Ref と比べて十分小さい列は 0 に戻す（列ごとの相対判定なので、exp(t) のような
    # 桁違いに大きい列があっても他の列は巻き込まない）。
    tiny = norms <= 1e-10 * np.linalg.norm(Ref, axis=0)
    J[:, tiny] = 0.0
    scale = np.where(tiny, 1.0, norms)
    _, S, Vt = np.linalg.svd(J / scale, full_matrices=True)
    smax = S[0] if len(S) else 1.0
    rank = int(np.sum(S > tol * smax))
    # 閾値付近の特異値（判定の信頼度の目安）: 残った最小の特異値と、捨てた最大の特異値
    kept_min = float(S[rank - 1] / smax) if rank else float("nan")
    dropped_max = float(S[rank] / smax) if rank < len(S) else 0.0
    N = Vt[rank:].T
    out = {"size": size, "n_rows": int(good.sum()), "n_cols": J.shape[1],
           "null_dim": int(N.shape[1]), "gap": {"kept_min": kept_min, "dropped_max": dropped_max},
           "pointwise": sorted(pw), "per_unknown": {}}
    for u in prob.unknowns:
        idx = [i for i, o in enumerate(owner) if o == u]
        if not idx or N.shape[1] == 0:
            out["per_unknown"][u] = {"dim": 0, "of": len(idx), "directions": []}
            continue
        # 次元はスケール済み座標（零空間の基底は正規直交）で絶対閾値で数える
        s = np.linalg.svd(N[idx], compute_uv=False)
        r = int(np.sum(s > 1e-6))
        dirs = []
        if u not in pw and r:
            P = N[idx] / scale[idx][:, None]       # 元の基底の係数に戻す
            U, _, _ = np.linalg.svd(P, full_matrices=False)
            R, _ = _rref_rows(U[:, :r].T.copy())
            for row in R:
                dirs.append(" ".join(f"{c:+.3g}·{labels[idx[j]]}"
                                     for j, c in enumerate(row) if abs(c) > 1e-6))
        out["per_unknown"][u] = {"dim": r, "of": len(idx), "directions": dirs}
    return out


def rigidity_report(prob, exprs, params=None, grid: int = 24) -> dict:
    small = rigidity(prob, exprs, params, "small", grid=grid)
    large = rigidity(prob, exprs, params, "large", grid=grid)
    t = prob.target
    ds, dl = small["per_unknown"][t]["dim"], large["per_unknown"][t]["dim"]
    nl = large["per_unknown"][t]["of"]
    if ds == dl:
        judge = f"stable: {t} の変形は {dl} 次元（基底を増やしても不変）"
    elif dl < nl - 2:
        judge = (f"check: {t} の変形 {ds} -> {dl} 次元。small 基底に無い方向があっただけの可能性が高い"
                 f"（large の方向を見て、既知の族のパラメータ微分で説明できるか確認）")
    else:
        judge = f"loose: {t} の変形が基底とほぼ同じだけある ({dl}/{nl})。強い補題ではなさそう"
    if large["gap"]["kept_min"] < 1e-8:
        judge += "  ※large は条件数が悪く、方向の係数表示は当てにならない（次元は概ね信頼可）"
    return {"small": small, "large": large, "judgement": judge,
            "target_dim": dl}
