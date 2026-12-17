"""實驗用的方格產生器。0 = 可走，1 = 牆；座標一律是 (列, 欄)。"""

from __future__ import annotations

import random


def open_grid(n: int) -> list[list[int]]:
    """全空方格：最短路徑就是對角線，長度 n。"""
    return [[0] * n for _ in range(n)]


def random_grid(n: int, p: float = 0.30, seed: int | None = None) -> list[list[int]]:
    """每格各自有 p 的機率是牆；起點與終點強制留空。

    seed 預設等於 n，所以「n = 100、隨機 30% 是牆」每次都是同一張圖。
    """
    rng = random.Random(n if seed is None else seed)
    g = [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]
    g[0][0] = g[n - 1][n - 1] = 0
    return g


def serpentine(n: int) -> list[list[int]]:
    """蛇形走道：每隔一列一道牆，左右交錯留一個缺口（8 方向也鑽不過去）。"""
    g = open_grid(n)
    for r in range(1, n - 1, 2):
        for c in range(n):
            g[r][c] = 1
        g[r][n - 1 if (r // 2) % 2 == 0 else 0] = 0
    g[n - 1][n - 1] = 0
    return g


def wall_goal(grid: list[list[int]]) -> list[list[int]]:
    """複製一份，把終點的三個鄰居改成牆（終點本身留空）→ 走不到。

    BFS 會把所有走得到的格子都處理完才發現走不到，是最壞情況。
    """
    n = len(grid)
    g = [row[:] for row in grid]
    for r, c in ((n - 2, n - 1), (n - 1, n - 2), (n - 2, n - 2)):
        g[r][c] = 1
    return g


def grid_from_walls(n: int, walls: list[tuple[int, int]]) -> list[list[int]]:
    g = open_grid(n)
    for r, c in walls:
        g[r][c] = 1
    return g
