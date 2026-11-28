"""関数方程式の問題定義と読み込み。

方程式は Python の式として書く:  "f(x + x*y) == f(x) + g(x)*h(y)"
  - 未知関数: unknowns（既定 f, g, h）
  - 変数: vars（既定 x, y）
  - 定義域 / 値域: "R", "R+", "R*"(0以外), "Q", "Z"
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

DOMAINS = ("R", "R+", "R*", "Q", "Z")


def split_eq(eq: str) -> tuple[str, str]:
    if eq.count("==") != 1:
        raise ValueError(f"方程式には '==' がちょうど1つ必要です: {eq!r}")
    lhs, rhs = eq.split("==")
    return lhs.strip(), rhs.strip()


@dataclass
class Problem:
    id: str
    eq: str
    domain: str = "R"
    codomain: str | None = None
    unknowns: list[str] = field(default_factory=lambda: ["f", "g", "h"])
    vars: list[str] = field(default_factory=lambda: ["x", "y"])
    target: str = "f"          # 決定されるかを調べる関数
    status: str = "open"       # open / filtered / conjecture / proved / reviewed / formalized / refuted
    lemma: str | None = None   # 対応する lemmas/ のファイル名
    notes: str = ""
    # 個別の未知関数の定義域・値域（省略時は domain/codomain）
    domains: dict[str, str] = field(default_factory=dict)
    codomains: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        if self.codomain is None:
            self.codomain = self.domain
        for d in [self.domain, self.codomain, *self.domains.values(), *self.codomains.values()]:
            if d not in DOMAINS:
                raise ValueError(f"未知の定義域 {d!r}（使えるのは {DOMAINS}）")
        self.lhs, self.rhs = split_eq(self.eq)
        self.lhs_code = compile(self.lhs, f"<{self.id}:lhs>", "eval")
        self.rhs_code = compile(self.rhs, f"<{self.id}:rhs>", "eval")

    def dom(self, u: str) -> str:
        return self.domains.get(u, self.domain)

    def cod(self, u: str) -> str:
        return self.codomains.get(u, self.codomain)

    def to_dict(self) -> dict:
        d = asdict(self)
        return {k: v for k, v in d.items() if v not in (None, "", {}, [])}


ROOT = Path(__file__).resolve().parent.parent
PROBLEM_DIR = ROOT / "problems"


def load_all(paths=None) -> dict[str, Problem]:
    paths = paths or sorted(PROBLEM_DIR.glob("*.json"))
    out: dict[str, Problem] = {}
    for p in paths:
        for d in json.loads(Path(p).read_text(encoding="utf-8")):
            prob = Problem(**d)
            if prob.id in out:
                raise ValueError(f"問題IDが重複しています: {prob.id}")
            out[prob.id] = prob
    return out


def get(pid: str) -> Problem:
    probs = load_all()
    if pid not in probs:
        raise KeyError(f"問題 {pid} が problems/*.json にありません")
    return probs[pid]
