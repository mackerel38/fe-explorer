"""fe-run の1ジョブ: `python -m fe $CMD` を時間制限つきで実行し、出力を out/ に置く。

時間切れでも、それまでの標準出力と results/log.jsonl への追記は残す
（finite は p ごとに1行ずつ出力するので、終わった p の結果は失われない）。
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

cmd = os.environ["CMD"]
idx = int(os.environ["IDX"])
limit = min(float(os.environ.get("MINUTES") or 340), 340) * 60

log = Path("results/log.jsonl")
log.parent.mkdir(exist_ok=True)
log.unlink(missing_ok=True)          # このジョブで追記された行だけを集める
out = Path("out")
out.mkdir(exist_ok=True)

t0 = time.time()
status = "ok"
with open(out / "stdout.txt", "w", encoding="utf-8") as fp:
    try:
        r = subprocess.run([sys.executable, "-m", "fe", *shlex.split(cmd)],
                           stdout=fp, stderr=subprocess.STDOUT, timeout=limit,
                           env={**os.environ, "PYTHONUNBUFFERED": "1"})
        code = r.returncode
        if code:
            status = f"error({code})"
    except subprocess.TimeoutExpired:
        code, status = 124, f"timeout({limit / 60:g}min)"

seconds = round(time.time() - t0, 1)
print((out / "stdout.txt").read_text(encoding="utf-8"))
print(f"[{status}] {seconds}s")
if log.exists():
    shutil.copy(log, out / "log.jsonl")
(out / "meta.json").write_text(json.dumps(
    {"i": idx, "cmd": cmd, "status": status, "seconds": seconds}, ensure_ascii=False))
sys.exit(0 if status == "ok" else 1)
