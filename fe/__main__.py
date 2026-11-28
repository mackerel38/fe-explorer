"""コマンドライン:  python -m fe <command> ...

  list                                   問題一覧
  finite  ID [-p 5 7]                    有限体 F_p での全探索フィルタ
  verify  ID --f EXPR --g EXPR --h EXPR [--i EXPR]  候補解の数値チェック（t を変数に書く）
  rigidity ID --f ... --g ... --h ...    既知解まわりの変形の次元（実数上）
  gen     [TEMPLATE] [-o FILE]           テンプレートから候補を生成（引数なしで一覧）
  scan    FILE [-p 5 7]                  生成した候補をまとめて finite にかけて順位付け
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from . import finite, numeric
from .generate import TEMPLATES, generate
from .problem import ROOT, Problem, load_all

LOG = ROOT / "results" / "log.jsonl"


def log(rec: dict):
    LOG.parent.mkdir(exist_ok=True)
    rec = {"time": datetime.now().isoformat(timespec="seconds"), **rec}
    with LOG.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(rec, ensure_ascii=False) + "\n")


def parse_params(items):
    out = {}
    for it in items or []:
        k, v = it.split("=")
        out[k] = float(v)
    return out


def exprs_from(args, prob):
    ex = {}
    for u in prob.unknowns:
        val = getattr(args, u, None)
        if val is None:
            sys.exit(f"--{u} を指定してください")
        ex[u] = val
    return ex


def cmd_list(args):
    for p in load_all().values():
        print(f"{p.id:22s} [{p.domain}->{p.codomain}] {p.status:10s} {p.eq}")


def cmd_finite(args):
    prob = load_all()[args.id]
    for p in args.p:
        t = time.time()
        r = finite.analyze(prob, p, node_budget=args.budget)
        r["seconds"] = round(time.time() - t, 2)
        print(json.dumps(r, ensure_ascii=False))
        log({"kind": "finite", "eq": prob.eq, "domain": prob.domain, **r})


def cmd_verify(args):
    prob = load_all()[args.id]
    ex = exprs_from(args, prob)
    r = numeric.verify(prob, ex, parse_params(args.param))
    print(json.dumps(r, ensure_ascii=False, indent=1))
    log({"kind": "verify", "id": prob.id, "eq": prob.eq, "solution": ex, **r})


def cmd_rigidity(args):
    prob = load_all()[args.id]
    ex = exprs_from(args, prob)
    v = numeric.verify(prob, ex, parse_params(args.param))
    if v["max_residual"] > 1e-7:
        sys.exit(f"指定した関数は解ではありません（残差 {v['max_residual']:.2e}）")
    r = numeric.rigidity_report(prob, ex, parse_params(args.param))
    t = prob.target
    print(r["judgement"])
    for s in ("small", "large"):
        pu = r[s]["per_unknown"][t]
        print(f"  [{s}] {t}: {pu['dim']}/{pu['of']} 次元  " + "; ".join(pu["directions"]))
        print(f"         pointwise 扱い: {r[s]['pointwise']}  gap={r[s]['gap']}")
    log({"kind": "rigidity", "id": prob.id, "eq": prob.eq, "solution": ex,
         "judgement": r["judgement"], "target_dim": r["target_dim"],
         "directions": r["large"]["per_unknown"][t]["directions"]})


def cmd_gen(args):
    if not args.template:
        for k, v in TEMPLATES.items():
            print(f"{k:16s} {v['form']}   [{v['domain']}]  -- {v['mechanism']}")
        return
    probs = generate(args.template)
    out = Path(args.o or ROOT / "problems" / f"gen-{args.template}.json")
    out.write_text(json.dumps(probs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(probs)} 件を {out} に書きました")


RANK = {"rigid-affine": 0, "rigid-power": 1, "loose": 3, "only-constant": 4,
        "no-solution": 5, "budget-exceeded": 2}


def cmd_scan(args):
    data = json.loads(Path(args.file).read_text(encoding="utf-8"))
    rows = []
    for d in data:
        prob = Problem(**d)
        res = []
        for p in args.p:
            t = time.time()
            r = finite.analyze(prob, p, node_budget=args.budget)
            r["seconds"] = round(time.time() - t, 2)
            res.append(r)
            log({"kind": "finite", "eq": prob.eq, "domain": prob.domain, **r})
            if r["verdict"] not in ("rigid-affine", "rigid-power", "budget-exceeded"):
                break   # 小さい p で脱落したら大きい p は省略
        worst = max(res, key=lambda r: RANK[r["verdict"]])
        rows.append((RANK[worst["verdict"]], prob, res))
        print(f"  {prob.id}: " + "  ".join(f"p={r['p']}:{r['verdict']}" for r in res), flush=True)
    rows.sort(key=lambda x: x[0])
    print("\n=== 有望（全ての p で f が 1次/べき型に限られた）===")
    for rank, prob, res in rows:
        if rank <= 1:
            cls = res[-1]["classes"]
            print(f"{prob.id:22s} {prob.eq:48s} {cls}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m fe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    a = sub.add_parser("finite"); a.add_argument("id"); a.add_argument("-p", type=int, nargs="+", default=[5, 7])
    a.add_argument("--budget", type=int, default=200_000)
    for name in ("verify", "rigidity"):
        a = sub.add_parser(name); a.add_argument("id")
        for u in ("f", "g", "h", "i"):
            a.add_argument(f"--{u}")
        a.add_argument("--param", nargs="*", help="a=1.5 のように式中の定数を与える")
    a = sub.add_parser("gen"); a.add_argument("template", nargs="?"); a.add_argument("-o")
    a = sub.add_parser("scan"); a.add_argument("file"); a.add_argument("-p", type=int, nargs="+", default=[5, 7])
    a.add_argument("--budget", type=int, default=200_000)
    args = ap.parse_args(argv)
    {"list": cmd_list, "finite": cmd_finite, "verify": cmd_verify, "rigidity": cmd_rigidity,
     "gen": cmd_gen, "scan": cmd_scan}[args.cmd](args)


if __name__ == "__main__":
    main()
