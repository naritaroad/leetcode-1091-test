"""src/layered.py 的測試（10 項，不含在 test_solution.py 的 45 項裡）。
執行：python -X utf8 -m pytest -q tests/test_layered.py

答案一律和 solution.shortest_path_bfs 比對。
"""

from __future__ import annotations

import random

import pytest

import grids as F
from layered import shortest_path_bfbnb, shortest_path_keep3
from solution import shortest_path_bfs

EXAMPLES = [
    [[0, 1], [1, 0]],                                   # 官方範例 1：2
    [[0, 0, 0], [1, 1, 0], [1, 1, 0]],                  # 官方範例 2：4
    [[1, 0, 0], [1, 1, 0], [1, 1, 0]],                  # 官方範例 3：-1
    [[0]],                                              # n = 1
    [[0, 0], [0, 1]],                                   # 終點是牆
    [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0]],  # BFS 與 A* 對照用的 5 × 5
]


def random_grids(count=600, seed=11):
    rng = random.Random(seed)
    for _ in range(count):
        n = rng.randint(1, 12)
        p = rng.choice([0.0, 0.2, 0.35, 0.5])
        yield [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]


@pytest.mark.parametrize("grid", EXAMPLES)
def test_examples(grid):
    ans = shortest_path_bfs(grid)
    assert shortest_path_keep3(grid) == ans
    n = len(grid)
    assert shortest_path_bfbnb(grid, n * n) == ans                  # 上界夠大：一定找得到
    if ans != -1:
        assert shortest_path_bfbnb(grid, ans) == ans                # 上界剛好等於答案
        assert shortest_path_bfbnb(grid, ans - 1) == -1             # 上界比答案小：找不到


def test_random_against_bfs():
    for grid in random_grids():
        ans = shortest_path_bfs(grid)
        n = len(grid)
        assert shortest_path_keep3(grid) == ans
        assert shortest_path_bfbnb(grid, n * n) == ans
        if ans != -1:
            assert shortest_path_bfbnb(grid, ans) == ans
            assert shortest_path_bfbnb(grid, ans - 1) == -1


@pytest.mark.parametrize("make", [F.open_grid, F.random_grid, F.serpentine])
def test_n100(make):
    grid = make(100)
    ans = shortest_path_bfs(grid)
    assert shortest_path_keep3(grid) == ans
    assert shortest_path_bfbnb(grid, ans) == ans
