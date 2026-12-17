"""用 sys.settrace 數 src/solution.py 裡 shortest_path_bfs 的「某幾行」實際執行了幾次。

數的是真正提交的那段程式，不是另寫一份加計數器的版本，所以次數就是那段程式的實際工作量。
要數的行用程式內容（MARKERS）找出行號，不寫死行號，改註解或排版也不會數錯行。
"""

from __future__ import annotations

import inspect
import sys

import common  # noqa: F401（設定 sys.path）
import solution

# 名稱 -> 該行一定包含、而且在函式裡只出現一次的文字
MARKERS = {
    "early_return": "# 一定走不到",                       # 起點或終點是牆，直接回傳 -1
    "built_table": "dist = [[0] * n for _ in range(n)]",  # 建 n × n 距離表
    "pops": "queue.popleft()",                          # 從列隊取出一格
    "checks": "nr, nc = r + dr, c + dc",                # 檢查一個鄰居（每次取出做 8 次）
    "enqueues": "queue.append((nr, nc))",               # 新格子放進列隊
}

_TARGET = solution.shortest_path_bfs.__code__


def marker_lines() -> dict[str, int]:
    """回傳 {名稱: 原始檔行號}。"""
    src, start = inspect.getsourcelines(solution.shortest_path_bfs)
    out = {}
    for key, text in MARKERS.items():
        hits = [start + k for k, line in enumerate(src) if text in line]
        assert len(hits) == 1, (key, hits)
        out[key] = hits[0]
    return out


_LINES = marker_lines()
_BY_LINE = {line: key for key, line in _LINES.items()}


def count_lines(grid: list[list[int]]) -> tuple[int, dict[str, int]]:
    """執行 shortest_path_bfs(grid)，回傳 (答案, {名稱: 執行次數})。"""
    counts = {key: 0 for key in MARKERS}

    def local(frame, event, arg):
        if event == "line":
            key = _BY_LINE.get(frame.f_lineno)
            if key is not None:
                counts[key] += 1
        return local

    def glob(frame, event, arg):
        return local if frame.f_code is _TARGET else None

    old = sys.gettrace()
    sys.settrace(glob)
    try:
        result = solution.shortest_path_bfs(grid)
    finally:
        sys.settrace(old)
    return result, counts
