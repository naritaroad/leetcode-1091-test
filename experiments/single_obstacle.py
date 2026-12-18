"""實驗 6：空曠方格＋中央一塊障礙（輸出 data/single_obstacle.json）。

方格是實驗 3「繞過中央障礙」按比例放大：n × n 的空方格，中間一塊正方形的牆，
範圍是第 n·5/16 到 n·11/16 − 1 列、同樣範圍的欄（16 × 16 時是第 5–10 列、第 5–10 欄；
100 × 100 時是第 31–67 列、第 31–67 欄）。

比較四種做法，量測定義和實驗 5 相同（heuristic_keep3.run_all）：
  bfs_full    BFS 完整標記
  astar       A* 完整標記（Chebyshev）
  bfs_keep3   BFS 只留 3 層
  iter_slack  剪枝＋只留 3 層，不知道答案：上界 U = n、n + 1、n + 2、n + 4…逐輪重跑

執行（在 repo 根目錄，約 10 秒）：python -X utf8 experiments/single_obstacle.py [--out 資料夾]
"""

from __future__ import annotations

from common import out_dir_from_args, write_json
from heuristic_keep3 import open_cells, run_all

KEYS = ["bfs_full", "astar", "bfs_keep3", "iter_slack"]


def center_block(n: int) -> list[list[int]]:
    g = [[0] * n for _ in range(n)]
    lo, hi = n * 5 // 16, n * 11 // 16
    for r in range(lo, hi):
        for c in range(lo, hi):
            g[r][c] = 1
    return g


def run() -> dict:
    out = {}
    for n in (16, 100):
        g = center_block(n)
        ref, rows = run_all(g)
        out[str(n)] = {"answer": ref, "open_cells": open_cells(g),
                       "block": [n * 5 // 16, n * 11 // 16 - 1],
                       "rows": {k: {x: rows[k].get(x) for x in ("pops", "peak", "rounds")} for k in KEYS}}
    return out


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    res = run()
    path = write_json(out / "single_obstacle.json", res)
    for n, v in res.items():
        print(f"n = {n}：答案 {v['answer']}，可走格 {v['open_cells']}")
        for k in KEYS:
            r = v["rows"][k]
            print(f"  {k:11s} 取出 {r['pops']:6,}  存放 {r['peak']:6,}" + (f"  {r['rounds']} 輪" if r["rounds"] else ""))
    print("寫入：", path)


if __name__ == "__main__":
    main()
