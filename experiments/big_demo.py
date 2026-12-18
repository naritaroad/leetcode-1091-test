"""實驗 7：50 × 50 隨機方格與迷宮上的「剪枝＋只留 3 層＋逐輪加大上界」（輸出 data/big_demo.json）。

報告裡 50 × 50 循環動畫旁邊的數字來自這裡；這支程式只做計算，不畫動畫。

方格：
  random  grids.random_grid(50, 0.30, seed)，seed 從 50 開始往上找第一個走得到終點的
  maze    25 × 25 個房間（偶數座標）用深度優先挖通道（seed = 7），走道寬 1 格；
          8 方向斜走只能繞過轉角，不會穿牆。終點 (49, 49) 打開，從 (48, 48) 斜走一步就到

做法：上界 U 從 n 開始，找不到就 U = n + 1、n + 2、n + 4…重跑（同實驗 5 的 iter_slack）；
某一輪沒剪掉任何格子還找不到，就是走不到。每一層的規則和 layered.shortest_path_bfbnb 相同。
最後的答案會和 solution.shortest_path_bfs、layered.shortest_path_bfbnb(grid, U) 對答案。

欄位：
  rounds      跑了幾輪；U 是每一輪的上界
  pops        各輪取出次數加總；final_pops 是最後一輪的取出次數
  stored      各輪、各層結束時「上一層＋目前層＋下一層」格數的最大值
  open_cells  可走的格數；bfs_pops 是 BFS 完整標記的取出次數，對照用

執行（在 repo 根目錄，幾秒內完成）：python -X utf8 experiments/big_demo.py [--out 資料夾]
"""

from __future__ import annotations

import random

from common import out_dir_from_args, write_json  # 先 import：把 src/ 加進 sys.path

import layered  # noqa: E402
import solution  # noqa: E402
from grids import random_grid  # noqa: E402

N = 50
GOAL = (N - 1, N - 1)


def make_maze(seed: int = 7) -> list[list[int]]:
    rng = random.Random(seed)
    g = [[1] * N for _ in range(N)]
    rooms = N // 2
    g[0][0] = 0
    seen, stack = {(0, 0)}, [(0, 0)]
    while stack:
        r, c = stack[-1]
        nb = [(r + dr, c + dc) for dr, dc in ((0, 2), (2, 0), (0, -2), (-2, 0))
              if 0 <= r + dr < 2 * rooms and 0 <= c + dc < 2 * rooms and (r + dr, c + dc) not in seen]
        if not nb:
            stack.pop()
            continue
        nr, nc = rng.choice(nb)
        g[(r + nr) // 2][(c + nc) // 2] = 0
        g[nr][nc] = 0
        seen.add((nr, nc))
        stack.append((nr, nc))
    g[N - 1][N - 1] = 0
    return g


def reachable_random(p: float = 0.30, seed: int = N) -> tuple[list[list[int]], int]:
    while True:
        grid = random_grid(N, p, seed=seed)
        if solution.shortest_path_bfs(grid) != -1:
            return grid, seed
        seed += 1


def neighbors(grid, r, c):
    for dr, dc in solution.DIRECTIONS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < N and 0 <= nc < N and grid[nr][nc] == 0:
            yield nr, nc


def h_of(cell) -> int:
    return solution.chebyshev(cell[0], cell[1], N)


def one_round(grid, U: int) -> dict:
    """一輪剪枝＋只留 3 層。回傳答案（或 -1）、取出次數、剪掉次數、三層格數的最大值。"""
    if 1 + h_of((0, 0)) > U:
        return {"answer": -1, "pops": 0, "pruned": 1, "stored": 0}
    prev, cur, d = set(), {(0, 0)}, 1
    pops = pruned = stored = 0
    while cur:
        nxt = set()
        for cell in sorted(cur):
            pops += 1
            if cell == GOAL:
                stored = max(stored, len(prev) + len(cur))
                return {"answer": d, "pops": pops, "pruned": pruned, "stored": stored}
            for nb in neighbors(grid, *cell):
                if nb in prev or nb in cur or nb in nxt:
                    continue
                if d + 1 + h_of(nb) > U:
                    pruned += 1
                    continue
                nxt.add(nb)
        stored = max(stored, len(prev) + len(cur) + len(nxt))
        prev, cur, d = cur, nxt, d + 1
    return {"answer": -1, "pops": pops, "pruned": pruned, "stored": stored}


def run_iterative(grid) -> list[dict]:
    U0 = h_of((0, 0)) + 1                          # = n，任何路徑至少 n 格
    U, rounds = U0, []
    while True:
        r = one_round(grid, U)
        r["U"] = U
        rounds.append(r)
        if r["answer"] != -1 or r["pruned"] == 0:
            return rounds
        U = U0 + max(1, 2 * (U - U0))


def summarize(grid) -> dict:
    rounds = run_iterative(grid)
    final = rounds[-1]
    ans = solution.shortest_path_bfs(grid)
    assert final["answer"] == ans == layered.shortest_path_bfbnb(grid, final["U"]), (final, ans)
    return {"n": N, "answer": final["answer"], "rounds": len(rounds), "U": [r["U"] for r in rounds],
            "pops": sum(r["pops"] for r in rounds), "final_pops": final["pops"],
            "stored": max(r["stored"] for r in rounds), "open_cells": sum(row.count(0) for row in grid),
            "bfs_pops": len(solution.bfs_trace(grid).expanded)}


def run() -> dict:
    rgrid, seed = reachable_random()
    out = {"random": summarize(rgrid), "maze": summarize(make_maze())}
    out["random"]["seed"] = seed
    return out


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    res = run()
    path = write_json(out / "big_demo.json", res)
    for name, v in res.items():
        print(f"{name}：答案 {v['answer']}，{v['rounds']} 輪（U = {v['U']}），取出合計 {v['pops']:,} 次，"
              f"三層最多存 {v['stored']:,} 格，可走格 {v['open_cells']:,}，BFS 取出 {v['bfs_pops']:,}")
    print("寫入：", path)


if __name__ == "__main__":
    main()
