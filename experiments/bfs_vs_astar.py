"""實驗 3：BFS 與 A*（Chebyshev 距離）在同一張方格上展開幾格（輸出 data/bfs_vs_astar.json）。

「展開」＝從列隊（或優先列隊）取出、並檢查鄰居的格子；終點被取出時也算一格。
兩種做法找到的最短長度一定相同，差別在展開的格數。

方格：
  center    16 × 16，中央 6 × 6 是牆
  walls     16 × 16，兩道錯開的橫牆
  example2  題目範例 2（3 × 3）
  example1  題目範例 1（2 × 2）
  wall5     5 × 5，中間一道直牆（第 2 欄的第 1–3 列）

每個方格記錄 BFS 與 A* 的展開順序、每格距離、一條最短路徑（格式見 docs/data-format.md）。

執行（在 repo 根目錄）：python -X utf8 experiments/bfs_vs_astar.py [--out 資料夾]
"""

from __future__ import annotations

from common import out_dir_from_args, write_json
from grids import grid_from_walls
from solution import SearchResult, astar_trace, bfs_trace

SCENES = [
    {"id": "center", "name": "繞過中央障礙（16×16）",
     "grid": grid_from_walls(16, [(r, c) for r in range(5, 11) for c in range(5, 11)])},
    {"id": "walls", "name": "兩道牆（16×16）",
     "grid": grid_from_walls(16, [(4, c) for c in range(0, 11)] + [(10, c) for c in range(5, 16)])},
    {"id": "example2", "name": "題目範例 2（3×3）", "grid": [[0, 0, 0], [1, 1, 0], [1, 1, 0]]},
    {"id": "example1", "name": "題目範例 1（2×2）", "grid": [[0, 1], [1, 0]]},
    {"id": "wall5", "name": "中間一道牆（5×5）", "grid": grid_from_walls(5, [(1, 2), (2, 2), (3, 2)])},
]


def pack(res: SearchResult) -> dict:
    return {
        "length": res.length,
        "expanded": [list(x) for x in res.expanded],
        "discovered": [[list(x) for x in d] for d in res.discovered],
        "dist": {f"{r},{c}": v for (r, c), v in res.dist.items()},
        "path": [list(x) for x in res.path],
    }


def scene_data(scene: dict) -> dict:
    grid = scene["grid"]
    b, a = bfs_trace(grid), astar_trace(grid)
    assert b.length == a.length, "BFS 與 A* 長度不同，程式有錯"
    return {"id": scene["id"], "name": scene["name"], "n": len(grid), "grid": grid,
            "summary": {"length": b.length, "bfs_expanded": b.expanded_count, "astar_expanded": a.expanded_count},
            "bfs": pack(b), "astar": pack(a)}


def run() -> dict:
    return {"scenes": [scene_data(s) for s in SCENES]}


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    res = run()
    path = write_json(out / "bfs_vs_astar.json", res, indent=None)
    for s in res["scenes"]:
        m = s["summary"]
        print(f"{s['name']}: 長度 {m['length']}，BFS 展開 {m['bfs_expanded']}，A* 展開 {m['astar_expanded']}")
    print("寫入：", path)


if __name__ == "__main__":
    main()
