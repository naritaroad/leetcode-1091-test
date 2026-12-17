"""實驗 1：時間複雜度實測（輸出 data/complexity_counts.json）。

n = 10, 20, …, 100，各跑兩種方格：
  all_zero  全空方格（走得到，對角線長度 n）
  worst     終點的三個鄰居是牆：走不到，所有可走的格子都要處理完，是最壞情況

數 shortest_path_bfs 裡三行的實際執行次數，並檢查都不超過理論上限：
  pops      取出次數       ≤ n²
  checks    檢查鄰居次數   ≤ 8n²
  enqueues  放進列隊次數   ≤ n²

執行（在 repo 根目錄）：python -X utf8 experiments/complexity_counts.py [--out 資料夾]
"""

from __future__ import annotations

from common import out_dir_from_args, write_json
from grids import open_grid, wall_goal
from line_trace import count_lines


def run() -> list[dict]:
    rows = []
    for n in range(10, 101, 10):
        for case in ("all_zero", "worst"):
            grid = wall_goal(open_grid(n)) if case == "worst" else open_grid(n)
            result, cnt = count_lines(grid)
            row = dict(n=n, case=case, pops=cnt["pops"], checks=cnt["checks"], enqueues=cnt["enqueues"],
                       n2=n * n, eight_n2=8 * n * n)
            assert row["pops"] <= row["n2"] and row["checks"] <= row["eight_n2"] and row["enqueues"] <= row["n2"], row
            assert result == (-1 if case == "worst" else n), (row, result)
            rows.append(row)
    return rows


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    rows = run()
    path = write_json(out / "complexity_counts.json", rows)
    print(f"{'n':>4} {'case':>9} {'pops':>6} {'checks':>7} {'enq':>6} {'n^2':>6} {'8n^2':>7}")
    for r in rows:
        print(f"{r['n']:>4} {r['case']:>9} {r['pops']:>6} {r['checks']:>7} {r['enqueues']:>6} "
              f"{r['n2']:>6} {r['eight_n2']:>7}")
    print("寫入：", path)


if __name__ == "__main__":
    main()
