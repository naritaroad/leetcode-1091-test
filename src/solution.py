"""LeetCode 1091. Shortest Path in Binary Matrix：BFS 主解與 A* 對照。

題意：n × n 的 0/1 方格，0 可走、1 是障礙；每步可往 8 個方向移動。
從 (0, 0) 走到 (n-1, n-1)，回傳最短暢通路徑「經過的格數」（起點算 1），
走不到回傳 -1。限制 1 <= n <= 100。

本檔有兩個層次：
- shortest_path_bfs / shortest_path_astar：LeetCode 可直接提交的寫法，只回傳長度。
- bfs_trace / astar_trace：同樣的演算法，另外記錄展開順序、每格距離與路徑，
  給實驗程式（experiments/）與測試使用。兩者的「展開節點數」定義相同：
  從列隊（或優先列隊）取出、並檢查鄰居的格子數，終點被取出時也算一個。

複雜度（N = n² 個格子，每格最多 8 個鄰居）：
- BFS：每格最多進列隊一次 → 時間 O(n²)，空間 O(n²)（dist 表與列隊）。
- A*：用二元堆積（heapq）當優先列隊 → 最壞時間 O(n² log n)，空間 O(n²)。
  實務上展開的格子通常比 BFS 少很多，但最壞情況的上界多一個 log。
"""

from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass, field

# 8 個方向：(列的變化, 欄的變化)。順序固定，讓展開順序可重現。
# 先試往右下斜走：最短路徑常常不只一條，這個順序只決定畫出來的是哪一條
# （斜線較多、比較好看），不影響答案的長度。
DIRECTIONS: tuple[tuple[int, int], ...] = (
    (1, 1), (1, 0), (0, 1), (1, -1),
    (-1, 1), (-1, 0), (0, -1), (-1, -1),
)

Cell = tuple[int, int]


# --------------------------------------------------------------------------
# LeetCode 提交版
# --------------------------------------------------------------------------

class Solution:
    """LeetCode 的介面：shortestPathBinaryMatrix(grid) -> int。"""

    def shortestPathBinaryMatrix(self, grid: list[list[int]]) -> int:  # noqa: N802（LeetCode 規定的名稱）
        return shortest_path_bfs(grid)


def shortest_path_bfs(grid: list[list[int]]) -> int:  # 輸入方格，回傳最短長度
    """BFS：第一次把終點從列隊取出時，它的距離就是最短長度。"""
    # ===== 1. 起點或終點是牆：直接回傳 -1 =====
    n = len(grid)                                # n = 方格邊長
    if grid[0][0] == 1 or grid[n-1][n-1] == 1:   # 起點或終點是牆
        return -1                                # 一定走不到
    # ===== 2. 準備距離表與列隊 =====
    dist = [[0] * n for _ in range(n)]           # 0 = 還沒走過
    dist[0][0] = 1                               # 起點算 1 格
    queue = deque([(0, 0)])                      # 起點放進列隊
    # ===== 3. BFS：一層一層往外擴散 =====
    while queue:                                 # 列隊有格子就繼續
        r, c = queue.popleft()                   # 取出最早放進去的格子
        if (r, c) == (n - 1, n - 1):             # 取出的是終點
            return dist[r][c]                    # 第一次取出終點＝最短
        # ===== 4. 檢查 8 個鄰居 =====
        for dr, dc in DIRECTIONS:                # 8 個方向逐一檢查
            nr, nc = r + dr, c + dc              # 鄰居的座標
            if (0 <= nr < n and 0 <= nc < n      # 沒有出界
                    and grid[nr][nc] == 0 and dist[nr][nc] == 0):  # 可走、未走過
                dist[nr][nc] = dist[r][c] + 1    # 距離 = 目前格 + 1
                queue.append((nr, nc))           # 放到列隊最後面
    # ===== 5. 列隊空了還沒到終點 =====
    return -1                                    # 走不到


def chebyshev(r: int, c: int, n: int) -> int:
    """(r, c) 到終點 (n-1, n-1) 的 Chebyshev 距離 max(|dr|, |dc|)。

    可以斜走、每步成本 1 的方格上，從 (r, c) 到終點至少要走這麼多步，
    所以它不會高估（admissible），而且相鄰兩格的值最多差 1（consistent）。
    因此 A* 第一次取出某格時，它的 g 值就是最短距離。
    """
    return max(n - 1 - r, n - 1 - c)


def shortest_path_astar(grid: list[list[int]]) -> int:  # 輸入方格，回傳最短長度
    """A*：優先展開 f = g + h 最小的格子，h 用 Chebyshev 距離（和 astar_trace 的展開順序相同）。"""
    # ===== 1. 起點或終點是牆：直接回傳 -1 =====
    n = len(grid)                                # n = 方格邊長
    if grid[0][0] == 1 or grid[n-1][n-1] == 1:   # 起點或終點是牆
        return -1                                # 一定走不到
    # ===== 2. 準備 g 表與優先列隊 =====
    g = {(0, 0): 1}                              # g = 已走格數，起點算 1
    h0 = chebyshev(0, 0, n)                      # h = 離終點至少還要幾步
    heap = [(1 + h0, h0, 0, (0, 0))]             # (f, h, 放入順序, 格子)
    order = 0                                    # 放入順序：平手時先進先出
    done = set()                                 # 已經展開過的格子
    # ===== 3. 每次取出 f 最小的格子 =====
    while heap:                                  # 優先列隊有格子就繼續
        f, h, _, (r, c) = heapq.heappop(heap)    # f 最小；平手選 h 小
        if (r, c) in done:                       # 這格已經展開過
            continue                             # 舊的重複項目，跳過
        done.add((r, c))                         # 標記為已展開
        if (r, c) == (n - 1, n - 1):             # 取出的是終點
            return g[(r, c)]                     # 第一次取出終點＝最短
        # ===== 4. 更新 8 個鄰居 =====
        for dr, dc in DIRECTIONS:                # 8 個方向逐一檢查
            nr, nc = r + dr, c + dc              # 鄰居的座標
            if (0 <= nr < n and 0 <= nc < n      # 沒有出界
                    and grid[nr][nc] == 0 and (nr, nc) not in done):  # 可走、未展開
                ng = g[(r, c)] + 1               # 經過目前格的格數
                if ng < g.get((nr, nc), n * n + 1):  # 比原本記的更短
                    g[(nr, nc)] = ng             # 更新已走格數
                    nh = chebyshev(nr, nc, n)    # 估計剩下幾步
                    order += 1                   # 放入順序加 1
                    heapq.heappush(heap, (ng + nh, nh, order, (nr, nc)))  # 放進優先列隊
    # ===== 5. 優先列隊空了還沒到終點 =====
    return -1                                    # 走不到


# --------------------------------------------------------------------------
# 記錄過程的版本（實驗與測試用）
# --------------------------------------------------------------------------

@dataclass
class SearchResult:
    """一次搜尋的完整紀錄。座標一律是 (列, 欄)。"""

    algorithm: str
    n: int
    length: int                                   # 最短長度（格數），走不到為 -1
    expanded: list[Cell] = field(default_factory=list)          # 展開順序
    discovered: list[list[Cell]] = field(default_factory=list)  # 每次展開新發現的格子
    dist: dict[Cell, int] = field(default_factory=dict)         # 每個被發現格子的距離（格數）
    path: list[Cell] = field(default_factory=list)              # 一條最短路徑（含起終點）

    @property
    def expanded_count(self) -> int:
        return len(self.expanded)


def _rebuild_path(parent: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    path: list[Cell] = []
    cur: Cell | None = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def bfs_trace(grid: list[list[int]]) -> SearchResult:
    """和 shortest_path_bfs 完全相同的 BFS，另外記錄展開順序與路徑。"""
    n = len(grid)
    result = SearchResult("BFS", n, -1)
    if grid[0][0] == 1 or grid[n - 1][n - 1] == 1:
        return result

    start, goal = (0, 0), (n - 1, n - 1)
    parent: dict[Cell, Cell | None] = {start: None}
    result.dist[start] = 1
    queue: deque[Cell] = deque([start])

    while queue:
        cell = queue.popleft()
        r, c = cell
        result.expanded.append(cell)
        if cell == goal:
            result.discovered.append([])
            result.length = result.dist[cell]
            result.path = _rebuild_path(parent, goal)
            return result
        new_cells: list[Cell] = []
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            nr, nc = nxt
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0 and nxt not in result.dist:
                result.dist[nxt] = result.dist[cell] + 1
                parent[nxt] = cell
                queue.append(nxt)
                new_cells.append(nxt)
        result.discovered.append(new_cells)
    return result


def astar_trace(grid: list[list[int]]) -> SearchResult:
    """A*（Chebyshev 啟發函數），記錄展開順序與路徑。

    優先列隊的排序鍵是 (f, h, 加入順序)：f 相同時先展開離終點較近（h 較小）的格子，
    再相同就先進先出。這是常見的平手處理方式，能減少不必要的展開，而且結果可重現。
    使用「延遲刪除」：同一格可能被放進堆積多次，取出時若已展開過就跳過。
    """
    n = len(grid)
    result = SearchResult("A*", n, -1)
    if grid[0][0] == 1 or grid[n - 1][n - 1] == 1:
        return result

    start, goal = (0, 0), (n - 1, n - 1)
    g: dict[Cell, int] = {start: 1}                # 和 BFS 一樣以「格數」計，起點 = 1
    parent: dict[Cell, Cell | None] = {start: None}
    closed: set[Cell] = set()
    counter = 0
    h0 = chebyshev(0, 0, n)
    heap: list[tuple[int, int, int, Cell]] = [(1 + h0, h0, counter, start)]

    while heap:
        _, _, _, cell = heapq.heappop(heap)
        if cell in closed:                          # 舊的重複項目，略過
            continue
        closed.add(cell)
        r, c = cell
        result.expanded.append(cell)
        if cell == goal:
            result.discovered.append([])
            result.length = g[cell]
            result.dist = dict(g)
            result.path = _rebuild_path(parent, goal)
            return result
        new_cells: list[Cell] = []
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            nr, nc = nxt
            if not (0 <= nr < n and 0 <= nc < n) or grid[nr][nc] == 1 or nxt in closed:
                continue
            ng = g[cell] + 1
            if ng < g.get(nxt, 1 << 30):
                if nxt not in g:
                    new_cells.append(nxt)
                g[nxt] = ng
                parent[nxt] = cell
                h = chebyshev(nr, nc, n)
                counter += 1
                heapq.heappush(heap, (ng + h, h, counter, nxt))
        result.discovered.append(new_cells)
    result.dist = dict(g)
    return result


if __name__ == "__main__":
    examples = [
        ([[0, 1], [1, 0]], 2),
        ([[0, 0, 0], [1, 1, 0], [1, 1, 0]], 4),
        ([[1, 0, 0], [1, 1, 0], [1, 1, 0]], -1),
    ]
    for g_, want in examples:
        b, a = bfs_trace(g_), astar_trace(g_)
        print(f"{g_} -> BFS {b.length}（展開 {b.expanded_count}）, "
              f"A* {a.length}（展開 {a.expanded_count}），預期 {want}")
