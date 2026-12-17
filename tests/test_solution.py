"""src/solution.py 的測試（45 項）。執行：python -X utf8 -m pytest -q tests/test_solution.py

參考解 reference_length 刻意用和 BFS 完全不同的寫法（反覆鬆弛到不再變動，
類似 Bellman-Ford），兩邊答案一致才算通過。
"""

from __future__ import annotations

import random
import time

import pytest

from solution import (
    DIRECTIONS,
    Solution,
    astar_trace,
    bfs_trace,
    chebyshev,
    shortest_path_astar,
    shortest_path_bfs,
)

INF = float("inf")


def reference_length(grid: list[list[int]]) -> int:
    """反覆鬆弛法：每輪讓每格 = min(自己, 鄰居 + 1)，直到沒有變化。慢但直觀。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    d = [[INF] * n for _ in range(n)]
    d[0][0] = 1
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                if grid[r][c]:
                    continue
                for dr, dc in DIRECTIONS:
                    pr, pc = r + dr, c + dc
                    if 0 <= pr < n and 0 <= pc < n and d[pr][pc] + 1 < d[r][c]:
                        d[r][c] = d[pr][pc] + 1
                        changed = True
    v = d[n - 1][n - 1]
    return -1 if v == INF else int(v)


def assert_valid_path(grid, result):
    """路徑要從左上到右下、每步是 8 方向相鄰、都踩在 0 上、格數等於答案。"""
    n = len(grid)
    path = result.path
    assert path[0] == (0, 0) and path[-1] == (n - 1, n - 1)
    assert len(path) == result.length
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        assert max(abs(r1 - r2), abs(c1 - c2)) == 1
    assert all(grid[r][c] == 0 for r, c in path)


ALL_SOLVERS = [shortest_path_bfs, shortest_path_astar, Solution().shortestPathBinaryMatrix]


# --------------------------------------------------------------------------
# 官方範例
# --------------------------------------------------------------------------

@pytest.mark.parametrize("solver", ALL_SOLVERS)
@pytest.mark.parametrize(
    "grid, expected",
    [
        ([[0, 1], [1, 0]], 2),                          # 範例 1：斜走一步
        ([[0, 0, 0], [1, 1, 0], [1, 1, 0]], 4),         # 範例 2
        ([[1, 0, 0], [1, 1, 0], [1, 1, 0]], -1),        # 範例 3：起點是 1
    ],
)
def test_official_examples(solver, grid, expected):
    assert solver(grid) == expected


# --------------------------------------------------------------------------
# 邊界情況
# --------------------------------------------------------------------------

EDGE_CASES = {
    "n=1 可走": ([[0]], 1),
    "n=1 障礙": ([[1]], -1),
    "起點是 1": ([[1, 0], [0, 0]], -1),
    "終點是 1": ([[0, 0], [0, 1]], -1),
    "整排牆擋住（無解）": ([[0, 0, 0], [1, 1, 1], [0, 0, 0]], -1),
    "被斜角牆圍住（無解）": ([[0, 1, 0], [1, 1, 0], [0, 0, 0]], -1),
    "只能斜著穿過縫": ([[0, 1, 1], [1, 0, 1], [1, 1, 0]], 3),
    "3×3 全空，斜走最短": ([[0] * 3 for _ in range(3)], 3),
}


@pytest.mark.parametrize("solver", ALL_SOLVERS)
@pytest.mark.parametrize("name", list(EDGE_CASES))
def test_edge_cases(solver, name):
    grid, expected = EDGE_CASES[name]
    assert solver(grid) == expected


def test_input_not_modified():
    grid = [[0, 0, 0], [1, 1, 0], [1, 1, 0]]
    snapshot = [row[:] for row in grid]
    for solver in ALL_SOLVERS:
        solver(grid)
    bfs_trace(grid)
    astar_trace(grid)
    assert grid == snapshot


# --------------------------------------------------------------------------
# 100 × 100 大圖（題目上限）
# --------------------------------------------------------------------------

def big_empty(n=100):
    return [[0] * n for _ in range(n)]


def big_serpentine(n=100):
    """蛇形迷宮：奇數列是牆，只在一端留一個缺口，缺口左右交替。"""
    g = [[0] * n for _ in range(n)]
    for r in range(1, n - 1, 2):                        # 最後兩列不放牆，終點才不會被堵住
        g[r] = [1] * n
        gap = n - 1 if (r // 2) % 2 == 0 else 0
        g[r][gap] = 0
    return g


def test_big_empty_grid():
    g = big_empty()
    assert shortest_path_bfs(g) == 100                  # 對角線 100 格
    assert shortest_path_astar(g) == 100
    assert reference_length(g) == 100


def test_big_blocked_corner():
    g = big_empty()
    g[99][99] = 1
    assert shortest_path_bfs(g) == -1 and shortest_path_astar(g) == -1


def test_big_wall_no_path():
    g = big_empty()
    g[50] = [1] * 100                                   # 整列牆，8 方向也過不去
    assert shortest_path_bfs(g) == -1 and shortest_path_astar(g) == -1


def test_big_serpentine_matches_reference():
    g = big_serpentine()
    want = reference_length(g)
    assert want > 1000                                  # 真的是一條很長的路
    b, a = bfs_trace(g), astar_trace(g)
    assert b.length == a.length == want
    assert_valid_path(g, b)
    assert_valid_path(g, a)


def test_big_grids_are_fast():
    """n = 100 時 BFS 與 A* 各跑 20 次，總時間應遠低於 LeetCode 的時限。"""
    grids = [big_empty(), big_serpentine()]
    rng = random.Random(7)
    grids.append([[1 if rng.random() < 0.3 else 0 for _ in range(100)] for _ in range(100)])
    grids[-1][0][0] = grids[-1][99][99] = 0
    t0 = time.perf_counter()
    for _ in range(20):
        for g in grids:
            shortest_path_bfs(g)
            shortest_path_astar(g)
    elapsed = time.perf_counter() - t0
    print(f"\n120 次 100×100 搜尋共 {elapsed:.2f} 秒")
    assert elapsed < 30


# --------------------------------------------------------------------------
# 隨機比對：BFS、A*、參考解三方一致
# --------------------------------------------------------------------------

def random_grid(rng, n, p):
    g = [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]
    if rng.random() < 0.8:                              # 大多數讓起終點可走，才會有路
        g[0][0] = g[n - 1][n - 1] = 0
    return g


def test_random_grids_agree():
    rng = random.Random(1091)
    cases = 0
    for _ in range(1500):
        n = rng.randint(1, 12)
        g = random_grid(rng, n, rng.choice([0.1, 0.2, 0.3, 0.4, 0.5]))
        want = reference_length(g)
        b, a = bfs_trace(g), astar_trace(g)
        assert shortest_path_bfs(g) == b.length == a.length == want, g
        if want != -1:
            assert_valid_path(g, b)
            assert_valid_path(g, a)
            assert a.expanded_count <= len(b.dist)      # A* 不會展開 BFS 沒發現過的格子以外的數量
        cases += 1
    for _ in range(6):                                  # 幾組 n = 100 的隨機大圖
        g = random_grid(rng, 100, 0.3)
        assert shortest_path_bfs(g) == shortest_path_astar(g) == reference_length(g)
        cases += 1
    assert cases == 1506


# --------------------------------------------------------------------------
# 啟發函數的性質
# --------------------------------------------------------------------------

def steps_to_goal(grid):
    """從終點反向 BFS：每個可走格子到終點最少要走幾步（走不到的不列）。"""
    n = len(grid)
    goal = (n - 1, n - 1)
    if grid[n - 1][n - 1]:
        return {}
    steps = {goal: 0}
    frontier = [goal]
    while frontier:
        nxt = []
        for r, c in frontier:
            for dr, dc in DIRECTIONS:
                cell = (r + dr, c + dc)
                nr, nc = cell
                if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and cell not in steps:
                    steps[cell] = steps[(r, c)] + 1
                    nxt.append(cell)
        frontier = nxt
    return steps


@pytest.mark.parametrize("n", [1, 2, 5, 30])
def test_chebyshev_is_admissible_and_consistent(n):
    rng = random.Random(n)
    for p in (0.0, 0.2, 0.35):
        g = random_grid(rng, n, p)
        for (r, c), true_steps in steps_to_goal(g).items():
            assert chebyshev(r, c, n) <= true_steps     # 不高估（admissible）
            for dr, dc in DIRECTIONS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:         # 一致性（consistent）：相鄰兩格最多差 1
                    assert chebyshev(r, c, n) <= 1 + chebyshev(nr, nc, n)
    empty = big_empty(n)                                # 全空方格上兩者剛好相等
    assert all(chebyshev(r, c, n) == s for (r, c), s in steps_to_goal(empty).items())


def test_astar_expands_fewer_on_open_grid():
    g = big_empty(30)
    assert astar_trace(g).expanded_count < bfs_trace(g).expanded_count
