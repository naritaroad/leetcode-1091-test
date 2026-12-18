"""一次跑完 7 個實驗。

  python -X utf8 experiments/run_all.py            重跑全部實驗，覆寫 data/ 裡的 JSON
  python -X utf8 experiments/run_all.py --check    重跑到暫存資料夾，和 data/ 逐欄比對，不覆寫

--check 會忽略執行秒數（欄位 sec），其餘數字必須完全相同；有差異就列出位置並以結束碼 1 結束。
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from common import DATA, ROOT

EXPERIMENTS = [
    ("complexity_counts.py", "complexity_counts.json"),
    ("average_case.py", "case_counts.json"),
    ("bfs_vs_astar.py", "bfs_vs_astar.json"),
    ("forget_marks.py", "forget_marks.json"),
    ("heuristic_keep3.py", "heuristic_keep3.json"),
    ("single_obstacle.py", "single_obstacle.json"),
    ("big_demo.py", "big_demo.json"),
]
IGNORED_KEYS = {"sec"}


def diff(a, b, where="$") -> list[str]:
    """回傳 a、b 不同的位置（忽略 IGNORED_KEYS）。"""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            if k in IGNORED_KEYS:
                continue
            if k not in a or k not in b:
                out.append(f"{where}.{k}：只有一邊有")
            else:
                out += diff(a[k], b[k], f"{where}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{where}：長度 {len(a)} ≠ {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diff(x, y, f"{where}[{i}]")]
    if isinstance(a, float) or isinstance(b, float):
        ok = isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-12)
        return [] if ok else [f"{where}：{a!r} ≠ {b!r}"]
    return [] if a == b else [f"{where}：{a!r} ≠ {b!r}"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="重跑到暫存資料夾並和 data/ 比對")
    args = parser.parse_args()

    tmp = tempfile.TemporaryDirectory() if args.check else None
    out = Path(tmp.name) if tmp else DATA
    failed = False
    for script, name in EXPERIMENTS:
        t0 = time.perf_counter()
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "experiments" / script), "--out", str(out)],
                       check=True, stdout=subprocess.DEVNULL)
        took = time.perf_counter() - t0
        if not args.check:
            print(f"{script:<22} → data/{name}（{took:.1f} 秒）")
            continue
        new = json.loads((out / name).read_text(encoding="utf-8"))
        old = json.loads((DATA / name).read_text(encoding="utf-8"))
        problems = diff(old, new)
        status = "一致" if not problems else f"有 {len(problems)} 處不同"
        print(f"{script:<22} vs data/{name}：{status}（{took:.1f} 秒）")
        for p in problems[:10]:
            print("    ", p)
        failed |= bool(problems)
    if tmp:
        tmp.cleanup()
    if args.check:
        print("全部一致" if not failed else "有差異")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
