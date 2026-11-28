"""テンプレートから候補方程式を系統的に作る。

ランダムに式を作るのではなく、「効きそうな仕組み」ごとにテンプレートを用意し、
スロットに入る項を総当たりする。新しいテンプレートは TEMPLATES に足すだけ。
（Claude Code には、証明できた補題の『仕組み』からテンプレートを作らせる想定）
"""
from __future__ import annotations

import hashlib
import itertools

TEMPLATES: dict[str, dict] = {
    # 平行移動 + 拡大で f をアフィンに追い込む系（L001 の一般化）
    "shift": {
        "form": "f({A} + g(x)) == {B} + h(x)",
        "domain": "R",
        "slots": {
            "A": ["x*y", "x*f(y)", "f(x)*y", "f(x)*f(y)", "f(x*y)", "x*y + y", "f(x)*f(y) + y"],
            "B": ["x*f(y)", "y*f(x)", "f(x)*f(y)", "x*y", "f(x*y)", "f(y)", "y", "x*f(y) + y"],
        },
        "mechanism": "x を固定すると y -> A は全単射/線形 -> 平行移動と拡大",
    },
    # 正の実数上の Pexider 型（P005 の仲間）
    "rplus-pexider": {
        "form": "f({A}) == f(x) + g(x)*h({C})",
        "domain": "R+",
        "slots": {
            "A": ["x + x*y", "x*y", "x + y", "x*y + y", "x + x*y + y", "x*(1 + y)**2", "x + y/x"],
            "C": ["y", "x*y", "y/x"],
        },
        "mechanism": "正値性で病的解を消す / 乗法群 R+ の指数関数的構造",
    },
    # 乗法的な形
    "rplus-mult": {
        "form": "f({A}) == {B}",
        "domain": "R+",
        "slots": {
            "A": ["x*f(y)", "x + f(y)", "x*y + g(x)", "f(x)*y", "x*f(x*y)"],
            "B": ["g(x)*f(y) + h(x)", "y*g(x) + h(x)", "f(x)*h(y)", "g(x) + h(y)"],
        },
        "mechanism": "正値性 + 単調性の自動導出",
    },
    # L001 の右辺の重み x を m(x) に変える。m が乗法的なら L001 の合成比較がそのまま通り、
    # f = a*m(t - t0) + b（中心つきべき）が出るはず。m が乗法的でなければ定数のみのはず。
    "weighted-shift": {
        "form": "f({A} + g(x)) == {M}*f(y) + h(x)",
        "domain": "R",
        "slots": {
            "A": ["x*y", "x*x*y", "y/x"],
            "M": ["x", "x**2", "x**3", "1/x", "x**(-2)", "1", "2*x", "(x + 1)", "-x"],
        },
        "mechanism": "平行移動 + 拡大。重み m の乗法性で f の形（中心つきべき / 定数）が決まる",
    },
}


def pid_for(tname: str, eq: str) -> str:
    return f"G-{tname}-{hashlib.sha1(eq.encode()).hexdigest()[:6]}"


def generate(tname: str) -> list[dict]:
    t = TEMPLATES[tname]
    names = list(t["slots"])
    out, seen = [], set()
    for combo in itertools.product(*[t["slots"][n] for n in names]):
        eq = t["form"].format(**dict(zip(names, combo)))
        if eq in seen:
            continue
        seen.add(eq)
        unknowns = [u for u in ("f", "g", "h") if f"{u}(" in eq]
        if "f" not in unknowns:
            continue
        out.append({
            "id": pid_for(tname, eq), "eq": eq, "domain": t["domain"],
            "unknowns": unknowns, "status": "open",
            "notes": f"template={tname}",
        })
    return out
