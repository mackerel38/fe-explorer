"""fe-run の各ジョブの成果物を results/ にまとめる。

  results/log.jsonl              各ジョブの追記分を連結（gha_run に run_id を入れる）
  results/runs/<run_id>/NN.txt    各コマンドの標準出力（先頭にコマンドと状態）
  results/runs/<run_id>/summary.md
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

art = Path(sys.argv[1])
run_id = os.environ.get("RUN_ID", "local")
label = os.environ.get("LABEL", "")
cmds = [c.strip() for c in os.environ.get("CMDS", "").replace(";", "\n").splitlines() if c.strip()]

outdir = Path("results/runs") / run_id
outdir.mkdir(parents=True, exist_ok=True)
log = Path("results/log.jsonl")

rows, new_lines = [], []
for i, cmd in enumerate(cmds):
    d = art / f"run-{i}"
    meta = {"status": "成果物なし（ジョブが途中で止まった）", "seconds": None}
    if (d / "meta.json").exists():
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    stdout = (d / "stdout.txt").read_text(encoding="utf-8") if (d / "stdout.txt").exists() else ""
    (outdir / f"{i:02d}.txt").write_text(
        f"# python -m fe {cmd}\n# status={meta['status']} seconds={meta['seconds']}\n{stdout}",
        encoding="utf-8")
    if (d / "log.jsonl").exists():
        for line in (d / "log.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                rec["gha_run"] = run_id
                new_lines.append(json.dumps(rec, ensure_ascii=False))
    rows.append(f"| {i:02d} | `{cmd}` | {meta['status']} | {meta['seconds']} |")

if new_lines:
    with log.open("a", encoding="utf-8") as fp:
        fp.write("\n".join(new_lines) + "\n")

now = datetime.now(timezone.utc).isoformat(timespec="seconds")
summary = "\n".join([
    f"# fe-run {run_id} {label}", "", f"- 時刻: {now}", f"- log.jsonl への追記: {len(new_lines)} 行", "",
    "| # | コマンド | 状態 | 秒 |", "|---|---|---|---|", *rows, ""])
(outdir / "summary.md").write_text(summary, encoding="utf-8")
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fp:
        fp.write(summary)
print(summary)
