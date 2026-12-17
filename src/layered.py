"""省空間的兩種寫法：只留最近 3 層標記，以及再加上 Chebyshev 剪枝。

- shortest_path_keep3：BFS 一層一層做，只記住上一層、目前層、下一層三層。
  Zhou & Hansen (2006) 第 3.4 節稱為 layered duplicate detection：無向圖裡，距離 d 的格子
  鄰居只在 d − 1、d、d + 1 層，所以更早的層可以丟掉。時間 O(n²) 不變，空間只剩三層的寬度。
- shortest_path_bfbnb：同上，再把 f = g + h 超過上界 limit 的格子丟掉（h 用 Chebyshev 距離）。
  Zhou & Hansen 稱為 breadth-first branch-and-bound（BFBnB）。limit 至少要等於答案才找得到；
  limit 剛好等於答案時，展開的格子和 A* 差不多，但同時存放的格子少很多。

方向順序、Chebyshev 距離沿用 solution.py。測試在 tests/test_layered.py；
時間與空間的實測見 experiments/forget_marks.py、experiments/heuristic_keep3.py。
"""

from __future__ import annotations

from solution import DIRECTIONS, chebyshev


def shortest_path_keep3(grid: list[list[int]]) -> int:  # 只留最近 3 層標記
    # ===== 1. 起點或終點是牆：直接回傳 -1 =====
    n = len(grid)                                # n = 方格邊長
    if grid[0][0] == 1 or grid[n-1][n-1] == 1:   # 起點或終點是牆
        return -1                                # 一定走不到
    # ===== 2. 只準備三層：上一層、目前層、下一層 =====
    prev, cur = set(), {(0, 0)}                  # 上一層（空的）、目前層（起點）
    steps = 1                                    # 目前層的距離，起點算 1
    # ===== 3. 一次處理一整層 =====
    while cur:                                   # 目前層有格子就繼續
        nxt = set()                              # 下一層，從空的開始
        for r, c in cur:                         # 逐一處理目前層的格子
            if (r, c) == (n - 1, n - 1):         # 是終點
                return steps                     # 第一次碰到終點＝最短
            for dr, dc in DIRECTIONS:            # 8 個方向逐一檢查
                nr, nc = r + dr, c + dc          # 鄰居的座標
                if (0 <= nr < n and 0 <= nc < n      # 沒有出界
                        and grid[nr][nc] == 0    # 可走
                        and (nr, nc) not in prev  # 不在上一層
                        and (nr, nc) not in cur  # 不在目前層
                        and (nr, nc) not in nxt):  # 不在下一層：是新格子
                    nxt.add((nr, nc))            # 放進下一層
        # ===== 4. 往外一層：最舊的上一層丟掉 =====
        prev, cur = cur, nxt                     # 目前層變上一層，下一層變目前層
        steps += 1                               # 距離加 1
    # ===== 5. 沒有下一層了還沒到終點 =====
    return -1                                    # 走不到


def shortest_path_bfbnb(grid: list[list[int]], limit: int) -> int:  # 剪枝＋只留 3 層
    # ===== 1. 起點或終點是牆、上界太小：回傳 -1 =====
    n = len(grid)                                # n = 方格邊長
    if grid[0][0] == 1 or grid[n-1][n-1] == 1:   # 起點或終點是牆
        return -1                                # 一定走不到
    if 1 + chebyshev(0, 0, n) > limit:           # 起點的 f 就超過上界
        return -1                                # 上界太小
    # ===== 2. 只準備三層：上一層、目前層、下一層 =====
    prev, cur = set(), {(0, 0)}                  # 上一層（空的）、目前層（起點）
    steps = 1                                    # 目前層的距離，起點算 1
    # ===== 3. 一次處理一整層 =====
    while cur:                                   # 目前層有格子就繼續
        nxt = set()                              # 下一層，從空的開始
        for r, c in cur:                         # 逐一處理目前層的格子
            if (r, c) == (n - 1, n - 1):         # 是終點
                return steps                     # 第一次碰到終點＝最短
            for dr, dc in DIRECTIONS:            # 8 個方向逐一檢查
                nr, nc = r + dr, c + dc          # 鄰居的座標
                f = steps + 1 + chebyshev(nr, nc, n)  # f = g + h
                if (0 <= nr < n and 0 <= nc < n      # 沒有出界
                        and grid[nr][nc] == 0    # 可走
                        and (nr, nc) not in prev  # 不在上一層
                        and (nr, nc) not in cur  # 不在目前層
                        and (nr, nc) not in nxt  # 不在下一層
                        and f <= limit):         # 不超過上界：沒被剪掉
                    nxt.add((nr, nc))            # 放進下一層
        # ===== 4. 往外一層：最舊的上一層丟掉 =====
        prev, cur = cur, nxt                     # 目前層變上一層，下一層變目前層
        steps += 1                               # 距離加 1
    # ===== 5. 沒有下一層了還沒到終點 =====
    return -1                                    # 走不到（或 limit 太小）
