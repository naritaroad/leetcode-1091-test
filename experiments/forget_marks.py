"""實驗 4：BFS 丟掉較早的標記，對時間、空間、正確性的影響（輸出 data/forget_marks.json）。

變體
  full     完整標記（src/solution.py 的寫法）：每格走過就永遠記住（dist 表）
  keep2    只記住目前層與下一層，上一層忘掉
  keep3    記住上一層、目前層、下一層（frontier search 的做法）
  none     完全不標記

量測
  pops     從列隊取出的次數（時間的代表）
  peak     同一時間存放的格子數最大值（列隊＋標記）＝空間的代表
  answer   回傳的最短長度；None 表示超過取出上限（爆掉）

方格（n = 100）：空方格、隨機 30% 是牆（seed = n）、蛇形走道（見 grids.py）。
另外記錄「只留 2 層」在空方格 n = 20、50、100 的取出次數（keep2_growth）。

執行（在 repo 根目錄）：
    python -X utf8 experiments/forget_marks.py [--out 資料夾]
"""
from __future__ import annotations

from collections import deque

from common import out_dir_from_args, write_json  # 先 import：把 src/ 加進 sys.path

import solution  # noqa: E402
from grids import open_grid, random_grid, serpentine

DIRS = solution.DIRECTIONS
CAP = 2_000_000          # 取出次數上限，超過就算爆掉


def nbrs(grid, r, c):
    n = len(grid)
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
            yield nr, nc


def bfs_full(grid):
    """和 solution.shortest_path_bfs 同一個寫法，另外記錄取出次數與峰值。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1, 0, 0
    dist = [[0] * n for _ in range(n)]
    dist[0][0] = 1
    q = deque([(0, 0)])
    marked = 1
    pops = peak = 0
    while q:
        peak = max(peak, len(q) + marked)
        r, c = q.popleft()
        pops += 1
        if (r, c) == (n - 1, n - 1):
            return dist[r][c], pops, peak
        for nr, nc in nbrs(grid, r, c):
            if dist[nr][nc] == 0:
                dist[nr][nc] = dist[r][c] + 1
                marked += 1
                q.append((nr, nc))
    return -1, pops, peak


def bfs_layers(grid, k):
    """一層一層做，只保留最近 k 層的標記；k=None 表示完全不標記。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1, 0, 0
    goal = (n - 1, n - 1)
    layer = [(0, 0)]
    history = deque([set(layer)])        # 目前層以前、還記得的層
    d, pops, peak = 1, 0, 0
    while layer:
        nxt, nxt_set = [], set()
        for cell in layer:
            pops += 1
            if cell == goal:
                return d, pops, peak
            if pops > CAP:
                return None, pops, peak
            for nb in nbrs(grid, *cell):
                if k is None:
                    nxt.append(nb)
                elif nb not in nxt_set and all(nb not in h for h in history):
                    nxt_set.add(nb)
                    nxt.append(nb)
            peak = max(peak, len(layer) + len(nxt) + sum(len(h) for h in history))
        layer = nxt
        d += 1
        if k is not None:
            history.append(nxt_set)
            while len(history) > k - 1:  # 目前層＋更早的 (k − 2) 層；下一層另外算
                history.popleft()
        if d > 4 * n * n:                # 走不到終點時，只留 2 層會一直來回，防止無窮迴圈
            return None, pops, peak
    return -1, pops, peak


GRIDS = {"空方格": open_grid, "隨機 30% 是牆": random_grid, "蛇形走道": serpentine}
VARIANTS = {"full": lambda g: bfs_full(g), "keep2": lambda g: bfs_layers(g, 2),
            "keep3": lambda g: bfs_layers(g, 3), "none": lambda g: bfs_layers(g, None)}


def run(n=100) -> dict:
    out = {"n": n, "cap": CAP, "grids": {}}
    for gname, make in GRIDS.items():
        grid = make(n)
        ref = solution.shortest_path_bfs(grid)
        rows = {}
        for vname, f in VARIANTS.items():
            ans, pops, peak = f(grid)
            assert ans is None or ans == ref, (gname, vname, ans, ref)   # 沒爆掉時答案一定和主解相同
            rows[vname] = {"answer": ans, "pops": pops, "peak": peak}
        assert rows["keep3"]["pops"] == rows["full"]["pops"]            # 留 3 層：時間和完整標記一樣
        out["grids"][gname] = {"answer": ref, "rows": rows}
    # 只留 2 層的成長：空方格 n = 20、50、100 的取出次數
    out["keep2_growth"] = {m: bfs_layers(open_grid(m), 2)[1] for m in (20, 50, 100)}
    return out


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    res = run()
    path = write_json(out / "forget_marks.json", res, indent=2)
    for g, v in res["grids"].items():
        print(g, "答案", v["answer"], {k: (r["answer"], r["pops"], r["peak"]) for k, r in v["rows"].items()})
    print("只留 2 層、空方格的取出次數：", res["keep2_growth"])
    print("寫入：", path)


if __name__ == "__main__":
    main()
