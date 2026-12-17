"""用隨機方格交叉驗證 solution.cpp 的 BFS 答案。

參考答案用另一種完全不同的方法算：反覆「鬆弛」（relaxation），
每一輪讓每一格的距離 = min(自己, 任一相鄰可走格的距離 + 1)，直到整張表不再變動。
這個方法慢，但很直觀，不用佇列，跟 BFS 的寫法沒有共用程式碼。

用法：
  python -X utf8 verify.py <solution.exe 的路徑>
  python -X utf8 verify.py --trace       只印出範例 2 的 BFS 逐步過程
"""
import random
import subprocess
import sys
from collections import deque

INF = float("inf")
DIRS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]


def reference(grid):
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    dist = [[INF] * n for _ in range(n)]
    dist[0][0] = 1
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                if grid[r][c]:
                    continue
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and dist[nr][nc] + 1 < dist[r][c]:
                        dist[r][c] = dist[nr][nc] + 1
                        changed = True
    d = dist[n - 1][n - 1]
    return -1 if d == INF else int(d)


def trace(grid):
    """照 solution.cpp 的順序跑 BFS，印出每次取出哪一格、放進哪些格。"""
    n = len(grid)
    dist = [[0] * n for _ in range(n)]
    dist[0][0] = 1
    q = deque([(0, 0)])
    step = 0
    print(f"初始：佇列 = {list(q)}，dist(0,0) = 1")
    while q:
        r, c = q.popleft()
        step += 1
        if (r, c) == (n - 1, n - 1):
            print(f"第 {step} 次取出 ({r},{c})，長度 {dist[r][c]}，是終點 → 回傳 {dist[r][c]}")
            return
        added = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if (dr, dc) == (0, 0):
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0 and dist[nr][nc] == 0:
                    dist[nr][nc] = dist[r][c] + 1
                    q.append((nr, nc))
                    added.append(((nr, nc), dist[nr][nc]))
        print(f"第 {step} 次取出 ({r},{c})，長度 {dist[r][c]}；新加入 {added}；佇列 = {list(q)}")
    print("佇列空了 → 回傳 -1")


def random_grid(rng, n, p):
    g = [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]
    if rng.random() < 0.85:          # 多數情況讓起終點可走，測得到真正的路徑
        g[0][0] = g[n - 1][n - 1] = 0
    return g


def main():
    if sys.argv[1:] == ["--trace"]:
        trace([[0, 0, 0], [1, 1, 0], [1, 1, 0]])
        return

    exe = sys.argv[1]
    rng = random.Random(1091)
    grids = []
    for _ in range(3000):
        grids.append(random_grid(rng, rng.randint(1, 12), rng.choice([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])))
    for p in (0.0, 0.2, 0.35, 0.45):  # 題目上限 n = 100
        grids.append(random_grid(rng, 100, p))

    data = [str(len(grids))]
    for g in grids:
        data.append(str(len(g)))
        data.extend(" ".join(map(str, row)) for row in g)
    out = subprocess.run([exe, "--stdin"], input="\n".join(data) + "\n",
                         capture_output=True, text=True, check=True).stdout.split()
    got = list(map(int, out))

    mismatches = 0
    reachable = 0
    for g, a in zip(grids, got):
        ref = reference(g)
        reachable += ref != -1
        if a != ref:
            mismatches += 1
            if mismatches <= 5:
                print("MISMATCH", len(g), "expected", ref, "got", a, g)
    print(f"cases: {len(grids)}（其中 n = 100 的 4 組），走得到的 {reachable} 組，走不到的 {len(grids) - reachable} 組")
    print(f"mismatches: {mismatches}")
    print("ALL MATCH" if mismatches == 0 and len(got) == len(grids) else "FAILED")
    sys.exit(0 if mismatches == 0 and len(got) == len(grids) else 1)


if __name__ == "__main__":
    main()
