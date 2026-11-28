#!/usr/bin/env python3
"""GitHub Pages 用の静的サイト「FE 補題一覧」を作る（補題の一覧と、補題ごとの命題・証明のページ）。

使い方: python3 scripts/build_site.py --out _site
入力: lemmas/INDEX.md の表（ID・方程式・関数・結論・状態・依存）と、lemmas/<ID>-*.md の「記号」「命題」「証明」の節。
載せるのは状態が known / proved / reviewed / formalized の補題だけ（予想・反証済みは載せない）。
補題ファイルのそれ以外の節（ツールの証拠、レビュー記録、メモなど）と、先頭の箇条書き（状態・問題 ID など）は載せない。
"""
import argparse
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEMMAS = ROOT / "lemmas"
TITLE = "FE 補題一覧"
SECTIONS = ["記号", "命題", "証明"]
SHOWN = {  # 状態 → (表示, CSS クラス)
    "known": ("既知", "kn"),
    "proved": ("未レビュー", "pr"),
    "reviewed": ("レビュー済み", "rv"),
    "formalized": ("形式化済み", "rv"),
}

CSS = """
* { box-sizing: border-box; }
body { color:#111; background:#f5f5f5; margin:0; font-family: system-ui, sans-serif; line-height:1.6; }
nav { background:#fff; border-bottom:1px solid #e5e5e5; }
nav div { max-width:1000px; margin:0 auto; padding:14px 20px; display:flex; gap:20px; align-items:center; }
nav a { color:#111; text-decoration:none; } nav a:hover { text-decoration:underline; }
nav .brand { font-weight:700; margin-right:auto; }
main { max-width:1000px; margin:0 auto; padding:28px 20px 60px; }
h1 { margin:0; font-size:1.6rem; }
h2.sec { margin:32px 0 14px; font-size:1.2rem; } h2.sec:first-of-type { margin-top:0; }
.list { display:grid; grid-template-columns:repeat(auto-fit,minmax(450px,1fr)); gap:16px; }
.card { display:block; color:inherit; text-decoration:none; border-left:6px solid; border-radius:10px; padding:18px 20px;
  transition: background .15s; }
.card.kn { background:#f1f4fb; border-left-color:#3451a3; } .card.kn:hover { background:#e6ecf8; }
.card.pr { background:#fff8df; border-left-color:#d99a00; } .card.pr:hover { background:#fff1bd; }
.card.rv { background:#f0f9f1; border-left-color:#2e7d32; } .card.rv:hover { background:#e6f5e8; }
.head { display:flex; justify-content:space-between; align-items:baseline; gap:12px; }
.head .id { font-weight:700; font-size:1.2rem; } .head .name { font-weight:600; margin-left:.5em; }
.head h1.id { font-size:1.6rem; } h1 .name { font-weight:600; margin-left:.4em; }
.status { font-weight:600; white-space:nowrap; font-size:.95rem; }
.kn .status { color:#3451a3; } .pr .status { color:#9a5b00; } .rv .status { color:#2e7d32; }
.eq { font-family: "Cambria Math", "STIX Two Math", "Latin Modern Math", Georgia, serif; font-size:1.12rem;
  margin:12px 0 4px; overflow-x:auto; white-space:nowrap; }
.sol { color:#444; font-size:.92rem; }
.card .eq { white-space:normal; }
.lemma .eq { font-size:1.4rem; margin:20px 0; white-space:normal; }
.lemma .sol { font-size:1rem; }
.sol.concl { color:#222; margin-top:2px; }
.src { color:#666; font-size:.9rem; margin-top:8px; }
h3 { margin:32px 0 10px; font-size:1.1rem; }
.body { background:#fff; border:1px solid #e2e2e2; border-radius:10px; padding:4px 20px; }
.body p, .body ul, .body table { margin:12px 0; }
.body ul { padding-left:1.4em; } .body ul.lab { list-style:none; padding-left:.4em; } .body li { margin:4px 0; } .body li > p { margin:6px 0; }
.body .eq { font-size:1.08rem; margin:10px 0 10px 1.2em; }
.body table { border-collapse:collapse; } .body th, .body td { border:1px solid #e2e2e2; padding:6px 10px; text-align:left; }
.body th { background:#fafafa; }
code { font-size:.9em; background:#f2f2f2; border-radius:4px; padding:0 4px; }
a { color:#3451a3; text-decoration:none; } a:hover { text-decoration:underline; }
.card a, .card { color:inherit; }
.pager { display:flex; justify-content:space-between; margin-top:28px; }
@media (max-width:640px) { .list { grid-template-columns:1fr; } .body { padding:4px 14px; } }
"""


def esc(s):
    return html.escape(str(s), quote=True)


def cells(line):
    """表の1行をセルに分ける（\\| はセルの区切りではない）。"""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]


# ---------------- 読み込み ----------------

def read_index():
    rows = []
    for line in (LEMMAS / "INDEX.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        c = cells(line)
        if len(c) < 6 or not re.fullmatch(r"[A-Z]\d{3}", c[0]) or c[4] not in SHOWN:
            continue
        files = sorted(LEMMAS.glob(f"{c[0]}-*.md"))
        if not files:
            raise SystemExit(f"{c[0]} の補題ファイルが lemmas/ にありません")
        rows.append({"id": c[0], "eq": c[1], "sig": c[2], "concl": c[3], "status": c[4], "dep": c[5],
                     "file": files[0]})
    rows.sort(key=lambda r: r["id"])
    return rows


def read_lemma(path):
    """(名前, {節の見出し: 本文}) を返す。名前は先頭の見出しから ID を除いたもの（方程式そのものなら空）。"""
    title, secs, cur = "", {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            cur = m.group(1)
            secs[cur] = []
            continue
        if cur is not None:
            secs[cur].append(line)
    name = re.sub(r"^[A-Z]\d{3}\s*", "", title)
    if "=" in name:
        name = ""
    return name, {k: "\n".join(v).strip("\n") for k, v in secs.items()}


# ---------------- Markdown（補題ファイルで使う範囲だけ）----------------

LIST_RE = re.compile(r"^( *)- (.*)$")


def indent(line):
    return len(line) - len(line.lstrip(" "))


class Ctx:
    def __init__(self, ids, cur=None, prefix=""):
        self.ids, self.cur, self.prefix = ids, cur, prefix


def inline(s, ctx):
    s = esc(s.replace("\\|", "|"))
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"\^([0-9A-Za-z]+)", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^{}]+)\}", r"<sub>\1</sub>", s)          # φ_{xz}
    s = re.sub(r"(?<=[^\W\d_])_([0-9A-Za-z])(?![0-9A-Za-z])", r"<sub>\1</sub>", s)   # φ_x

    def link(m):
        i = m.group(1)
        if i in ctx.ids and i != ctx.cur:
            return f'<a href="{ctx.prefix}{i}.html">{i}</a>'
        return i
    return re.sub(r"(?<![0-9A-Za-z])([KL]\d{3})(?![0-9A-Za-z])", link, s)


def collect_list(lines, i):
    """i 行目から始まる箇条書きを、項目ごとの行のリスト（項目の字下げを外したもの）にして返す。"""
    base = indent(lines[i])
    items = []
    while i < len(lines):
        line = lines[i]
        m = LIST_RE.match(line)
        if m and indent(line) == base:
            items.append([m.group(2)])
        elif not line.strip():
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j == len(lines) or indent(lines[j]) <= base and not (LIST_RE.match(lines[j]) and indent(lines[j]) == base):
                break
            items[-1].append("")
        elif indent(line) > base:
            items[-1].append(line[base + 2:] if indent(line) >= base + 2 else line.strip())
        else:
            break
        i += 1
    return items, i


def render(text, ctx):
    lines = text.split("\n")
    out, para, i = [], [], 0

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para), ctx) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush()
            i += 1
        elif line.startswith("|"):
            flush()
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out.append(table(lines[i:j], ctx))
            i = j
        elif LIST_RE.match(line) and indent(line) == 0:
            flush()
            items, i = collect_list(lines, i)
            lis = []
            for it in items:
                h = render("\n".join(it), ctx)
                if h.count("<p>") == 1 and h.startswith("<p>") and h.endswith("</p>"):
                    h = h[3:-4]
                lis.append(f"<li>{h}</li>")
            # 全項目が「(i) 」「(a) 」のような自前の番号で始まるなら黒丸は付けない
            labeled = all(re.match(r"\(\w{1,4}\) ", it[0]) for it in items)
            out.append(("<ul class=\"lab\">" if labeled else "<ul>") + "".join(lis) + "</ul>")
        elif indent(line) >= 2:          # 字下げした行は別行の数式
            flush()
            out.append(f'<div class="eq">{inline(line.strip(), ctx)}</div>')
            i += 1
        else:
            para.append(line.strip())
            i += 1
    flush()
    return "\n".join(out)


def table(lines, ctx):
    rows = [cells(l) for l in lines]
    head = rows[0]
    body = [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
    th = "".join(f"<th>{inline(c, ctx)}</th>" for c in head)
    trs = "".join("<tr>" + "".join(f"<td>{inline(c, ctx)}</td>" for c in r) + "</tr>" for r in body)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>"


# ---------------- ページ ----------------

def page(title, body, depth=0):
    up = "../" * depth
    nav = f'<nav><div><a class="brand" href="{up}index.html">{TITLE}</a></div></nav>'
    return (f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)}</title>'
            f'<style>{CSS}</style></head><body>{nav}<main>{body}</main></body></html>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="_site")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "p").mkdir(parents=True, exist_ok=True)

    rows = read_index()
    ids = {r["id"] for r in rows}
    for r in rows:
        r["name"], r["secs"] = read_lemma(r["file"])
        missing = [s for s in ("命題", "証明") if s not in r["secs"]]
        if missing:
            raise SystemExit(f"{r['file'].name} に節がありません: {missing}")
    used_by = {r["id"]: [s["id"] for s in rows
                         if s["id"] != r["id"] and re.search(rf"(?<![0-9A-Za-z]){r['id']}(?![0-9A-Za-z])", s["dep"])]
               for r in rows}

    def head(r, tag):
        label, cls = SHOWN[r["status"]]
        name = f'<span class="name">{esc(r["name"])}</span>' if r["name"] else ""
        return f'<div class="head"><{tag} class="id">{r["id"]}{name}</{tag}><span class="status">{label}</span></div>', cls

    def summary(r, ctx):
        return (f'<div class="sol">{inline(r["sig"], ctx)}</div>'
                f'<div class="sol concl">⇒ {inline(r["concl"], ctx)}</div>')

    # 補題ごとのページ
    for k, r in enumerate(rows):
        ctx = Ctx(ids, cur=r["id"])
        h, cls = head(r, "h1")
        body = f'<div class="lemma {cls}">{h}<div class="eq">{inline(r["eq"], ctx)}</div>{summary(r, ctx)}'
        rel = []
        if r["dep"] not in ("", "—"):
            rel.append(f"依存: {inline(r['dep'], ctx)}")
        if used_by[r["id"]]:
            rel.append("使われる先: " + "、".join(inline(i, ctx) for i in used_by[r["id"]]))
        if rel:
            body += f'<div class="src">{"　".join(rel)}</div>'
        body += "</div>"
        for s in SECTIONS:
            if s in r["secs"] and r["secs"][s].strip():
                body += f'<h3>{s}</h3><div class="body">{render(r["secs"][s], ctx)}</div>'
        prev_l = f'<a href="{rows[k - 1]["id"]}.html">← {rows[k - 1]["id"]}</a>' if k > 0 else "<span></span>"
        next_l = f'<a href="{rows[k + 1]["id"]}.html">{rows[k + 1]["id"]} →</a>' if k + 1 < len(rows) else "<span></span>"
        body += f'<div class="pager">{prev_l}{next_l}</div>'
        title = f'{r["id"]} {r["name"]}'.strip()
        (out / "p" / f'{r["id"]}.html').write_text(page(f"{title} | {TITLE}", body, depth=1), encoding="utf-8")

    # 一覧
    ctx = Ctx(set())   # カード全体がリンクなので、カードの中には補題へのリンクを作らない（<a> の入れ子を避ける）
    groups = [("既知の補題", [r for r in rows if r["status"] == "known"]),
              ("証明した補題", [r for r in rows if r["status"] != "known"])]
    body = ""
    for label, rs in groups:
        if not rs:
            continue
        cards = ""
        for r in rs:
            h, cls = head(r, "span")
            cards += (f'<a class="card {cls}" href="p/{r["id"]}.html">{h}'
                      f'<div class="eq">{inline(r["eq"], ctx)}</div>{summary(r, ctx)}</a>')
        body += f'<h2 class="sec">{label}</h2><div class="list">{cards}</div>'
    (out / "index.html").write_text(page(TITLE, body), encoding="utf-8")
    print(f"サイトを {out} に作成（補題 {len(rows)} 件）")


if __name__ == "__main__":
    main()
