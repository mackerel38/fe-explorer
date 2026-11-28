"""有限モデル F_p での全探索フィルタ。

方程式を F_p 上の関数 f, g, h について解き、「target（既定 f）として現れうる関数」を
すべて列挙する。g, h は f ごとに「存在すれば良い」ので、存在判定だけを行う。

定義域の対応（あくまでヒューリスティック）:
    R, Q, Z  ->  F_p 全体
    R+, R*   ->  F_p の 0 以外
引数が定義域外に出るインスタンスは「空虚に成立」として無視する（部分モデル）。

注意: F_p には順序がないので「正値性」「平方根の有無」などは再現されない。
ここで1次関数以外が出なければ『代数的に強く決まる』兆候、という程度の意味。
"""
from __future__ import annotations

import ast
import itertools
from collections import Counter

from .problem import Problem


class OutOfDomain(Exception):
    pass


class Missing(Exception):
    def __init__(self, key):
        self.key = key


class Budget(Exception):
    pass


class _ModOps(ast.NodeTransformer):
    """/ と ** を F_p 用の関数呼び出しに置き換える（他の演算は整数のまま、最後に mod p）。"""
    def visit_BinOp(self, node):
        self.generic_visit(node)
        name = {ast.Div: "_div", ast.Pow: "_pow"}.get(type(node.op))
        if name:
            return ast.copy_location(
                ast.Call(ast.Name(name, ast.Load()), [node.left, node.right], []), node)
        return node


def fp_set(p: int, dom: str) -> list[int]:
    return list(range(p)) if dom in ("R", "Q", "Z") else list(range(1, p))


class Table:
    def __init__(self, name, dom, p):
        self.name, self.dom, self.p = name, frozenset(dom), p
        self.vals: dict[int, int] = {}
        vals, domset = self.vals, self.dom

        def look(a):
            v = a % p
            if v in vals:
                return vals[v]
            if v not in domset:
                raise OutOfDomain
            raise Missing((name, v))

        self.look = look


class FiniteModel:
    """監視リスト付きの単純な CSP。各インスタンス (x,y) は『どの未定キーで止まっているか』を覚える。"""

    def __init__(self, prob: Problem, p: int, node_budget: int = 200_000):
        self.prob, self.p = prob, p
        self.tables = {u: Table(u, fp_set(p, prob.dom(u)), p) for u in prob.unknowns}
        self.cod = {u: fp_set(p, prob.cod(u)) for u in prob.unknowns}

        def _div(a, b):
            if b % p == 0:
                raise OutOfDomain
            return a * pow(b, -1, p)

        def _pow(a, k):
            if not isinstance(k, int):
                raise TypeError("F_p では整数乗のみ")
            if k < 0:
                if a % p == 0:
                    raise OutOfDomain
                return pow(pow(a, -1, p), -k, p)
            return pow(a, k, p)

        args = ", ".join(prob.unknowns + prob.vars)
        ns = {"__builtins__": {}, "_div": _div, "_pow": _pow}
        body = ast.unparse(_ModOps().visit(ast.parse(f"({prob.lhs}) - ({prob.rhs})", mode="eval")))
        exec(f"def _F({args}):\n    return {body}", ns)
        self.F = ns["_F"]
        self.looks = tuple(self.tables[u].look for u in prob.unknowns)
        var_vals = fp_set(p, prob.domain)
        self.instances = [self.looks + c
                          for c in itertools.product(var_vals, repeat=len(prob.vars))]
        self.nodes = 0
        self.budget = node_budget
        self.fc_keys = 10**9  # 前方検査するキー数の上限
        self.watch: dict[tuple, list[int]] = {}
        self.inconsistent = False
        for i in range(len(self.instances)):
            st = self._eval(i)
            if st is False:
                self.inconsistent = True
            elif st is not True:
                self.watch.setdefault(st, []).append(i)

    def _eval(self, i):
        """True(成立/空虚) / False(矛盾) / key(未定キー)"""
        try:
            return self.F(*self.instances[i]) % self.p == 0
        except OutOfDomain:
            return True
        except Missing as m:
            return m.key

    def _consistent_with(self, key, val) -> bool:
        t = self.tables[key[0]]
        t.vals[key[1]] = val
        try:
            return all(self._eval(i) is not False for i in self.watch.get(key, ()))
        finally:
            del t.vals[key[1]]

    def assign(self, key, val):
        """割り当てて監視リストを更新。戻り値: (矛盾?, undo情報)"""
        self.tables[key[0]].vals[key[1]] = val
        L = self.watch.pop(key, [])
        moved = []
        conflict = False
        for i in L:
            st = self._eval(i)
            if st is False:
                conflict = True
                break
            if st is not True:
                self.watch.setdefault(st, []).append(i)
                moved.append(st)
        return conflict, (key, L, moved)

    def undo(self, info):
        key, L, moved = info
        for k in reversed(moved):
            lst = self.watch[k]
            lst.pop()
            if not lst:
                del self.watch[k]
        if L:
            self.watch[key] = L
        del self.tables[key[0]].vals[key[1]]

    def exists(self) -> bool:
        """現在の部分割り当てを拡張する解が存在するか（必要なキーだけ割り当てる）。"""
        self.nodes += 1
        if self.nodes > self.budget:
            raise Budget
        if not self.watch:
            return True
        best = None
        keys = sorted(self.watch, key=lambda k: -len(self.watch[k]))[: self.fc_keys]
        for key in keys:
            okvals = [v for v in self.cod[key[0]] if self._consistent_with(key, v)]
            if not okvals:
                return False
            if best is None or len(okvals) < len(best[1]):
                best = (key, okvals)
                if len(okvals) == 1:
                    break
        key, okvals = best
        for v in okvals:
            conflict, info = self.assign(key, v)
            r = (not conflict) and self.exists()
            self.undo(info)
            if r:
                return True
        return False

    def target_solutions(self) -> list[tuple[int, ...]]:
        """target 関数として現れうる全テーブル（定義域の点の順）。"""
        if self.inconsistent:
            return []
        tu = self.prob.target
        pts = sorted(self.tables[tu].dom)
        out = []

        def rec(i):
            if not self.exists():
                return
            if i == len(pts):
                out.append(tuple(self.tables[tu].vals[a] for a in pts))
                return
            for v in self.cod[tu]:
                conflict, info = self.assign((tu, pts[i]), v)
                if not conflict:
                    rec(i + 1)
                self.undo(info)

        rec(0)
        return out


# ---------------- 分類 ----------------

def classify(table: tuple[int, ...], pts: list[int], p: int) -> str:
    vals = dict(zip(pts, table))
    if len(set(table)) == 1:
        return "constant"

    def fits(u):  # f = a*u(t) + b となる a, b があるか
        items = [(u[t], vals[t]) for t in pts]
        for (u1, v1), (u2, v2) in itertools.combinations(items, 2):
            if u1 != u2:
                a = (v1 - v2) * pow(u1 - u2, -1, p) % p
                b = (v1 - a * u1) % p
                return all((a * uu + b) % p == vv for uu, vv in items)
        return False

    if fits({t: t for t in pts}):
        return "affine"
    for k in range(2, p - 1):
        if fits({t: pow(t, k, p) for t in pts}):
            return f"power-affine(k={k})"
    # 中心をずらしたべき a(t - s)^k + b（重みつき L001 型で出る）。
    # k = p-2 は「1/(t-s)、ただし t = s では 0」、k = p-1 は「1点 s だけ値が違う」関数。
    for k in range(2, p):
        for s in range(p):
            if s == 0 and k < p - 1:
                continue        # 上の power-affine で調べ済み
            if fits({t: pow(t - s, k, p) for t in pts}):
                return f"shifted-power(k={k})"
    return "exotic"


def local_unknowns(prob: Problem) -> list[str]:
    """target 以外で、g(x) の形（第1変数そのもの）でしか現れない未知関数。"""
    others = [u for u in prob.unknowns if u != prob.target]
    tree = ast.parse(f"({prob.lhs}) - ({prob.rhs})", mode="eval")
    bad = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in others:
            a = node.args
            if not (len(a) == 1 and isinstance(a[0], ast.Name) and a[0].id == prob.vars[0]):
                bad.add(node.func.id)
    return [u for u in others if u not in bad]


class FastModel(FiniteModel):
    """x ごとに分離できる未知関数（g(x), h(x) の形でしか出ないもの）は x ごとの候補集合として持ち、
    残り（target と、h(y) のように別の引数で出るもの）を1点ずつ決めながら候補を絞る。"""

    def target_solutions(self):
        prob, p = self.prob, self.p
        tu = prob.target
        local = local_unknowns(prob)
        outer = [tu] + [u for u in prob.unknowns if u != tu and u not in local]
        pts = {u: sorted(self.tables[u].dom) for u in outer}
        keys = [(u, pts[u][i]) for i in range(max(len(v) for v in pts.values()))
                for u in outer if i < len(pts[u])]
        last_t = max(i for i, k in enumerate(keys) if k[0] == tu)
        xs = fp_set(p, prob.domain)
        rest = list(itertools.product(xs, repeat=len(prob.vars) - 1))
        F, looks = self.F, self.looks
        tt = self.tables[tu]

        def ok(x, combo):
            for u, c in zip(local, combo):
                tbl = self.tables[u]
                tbl.vals.clear()
                if c is not None:
                    tbl.vals[x] = c
            self.nodes += len(rest)
            if self.nodes > self.budget:
                raise Budget
            for r in rest:
                try:
                    if F(*looks, x, *r) % p:
                        return False
                except (OutOfDomain, Missing):
                    pass
            return True

        def combos(x):
            return itertools.product(*[
                self.cod[u] if x in self.tables[u].dom else [None] for u in local])

        cand = {x: [c for c in combos(x) if ok(x, c)] for x in xs}
        if not all(cand.values()):
            return []
        found: set = set()

        def rec(i, cand):
            if i == len(keys):
                found.add(tuple(tt.vals[a] for a in pts[tu]))
                return True
            u, a = keys[i]
            tbl = self.tables[u]
            any_found = False
            for v in self.cod[u]:
                tbl.vals[a] = v
                new = {}
                for x in xs:
                    lst = [c for c in cand[x] if ok(x, c)]
                    if not lst:
                        break
                    new[x] = lst
                else:
                    if rec(i + 1, new):
                        any_found = True
                        if i > last_t:      # target は確定済み: 他の枝を見る必要なし
                            del tbl.vals[a]
                            return True
                del tbl.vals[a]
            return any_found

        rec(0, cand)
        return sorted(found)


def analyze(prob: Problem, p: int = 5, node_budget: int = 200_000, max_examples: int = 5,
            method: str = "fast") -> dict:
    if method == "fast":
        fm = FastModel(prob, p, node_budget * 200)
    else:
        fm = FiniteModel(prob, p, node_budget)
    pts = sorted(fm.tables[prob.target].dom)
    try:
        sols = fm.target_solutions()
        complete = True
    except Budget:
        sols, complete = [], False
    counts = Counter(classify(s, pts, p) if s else "?" for s in sols)
    exotic = [dict(zip(pts, s)) for s in sols if classify(s, pts, p) == "exotic"][:max_examples]
    kinds = set(counts)
    nonconst = sum(c for k, c in counts.items() if k != "constant")
    if not complete:
        verdict = "budget-exceeded"
    elif not sols:
        verdict = "no-solution"
    elif nonconst == 0:
        verdict = "only-constant"
    elif kinds <= {"constant", "affine"}:
        verdict = "rigid-affine"
    elif "exotic" not in kinds:
        verdict = "rigid-power"
    else:
        verdict = "loose"
    return {
        "id": prob.id, "p": p, "complete": complete, "verdict": verdict,
        "n_target": len(sols), "classes": dict(counts),
        "exotic_examples": exotic, "nodes": fm.nodes, "method": method,
    }
