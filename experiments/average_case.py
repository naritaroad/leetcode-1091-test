"""實驗 2：最好、最壞、平均情況（輸出 data/case_counts.json）。

平均情況要先講好輸入怎麼產生。這裡假設「每一格各自有 p 的機率是牆（1）」，
起點與終點也一樣隨機（所以有一部分方格一開始就被擋住，直接回傳 -1）。
亂數種子固定為 1091，結果可重現；注意 by_p 和 by_n 共用同一個亂數產生器，順序不能換。

  by_p          n = 100，p = 0.1、0.2、0.3、0.4，各 60 組
  by_n          p = 0.3，n = 20、40、60、80、100，各 60 組
  best_example  最好情況 [[1, 0], [0, 0]]：起點是牆，不建表、不搜尋

每組記錄的欄位見 docs/data-format.md。「_run」結尾的平均只算真的開始搜尋的方格
（起點、終點都不是牆）。

執行（在 repo 根目錄）：python -X utf8 experiments/average_case.py [--out 資料夾]
"""

from __future__ import annotations

import random

from common import out_dir_from_args, write_json
from line_trace import count_lines


def traced_counts(grid) -> dict:
    result, c = count_lines(grid)
    return {"early_return": c["early_return"], "built_table": c["built_table"],
            "pops": c["pops"], "checks": c["checks"], "result": result}


def random_grid(rng: random.Random, n: int, p: float) -> list[list[int]]:
    return [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]


def summarize(n: int, p: float, samples: int, rng: random.Random) -> dict:
    rows = [traced_counts(random_grid(rng, n, p)) for _ in range(samples)]
    run = [r for r in rows if not r["early_return"]]

    def avg(key, rs):
        return sum(r[key] for r in rs) / len(rs) if rs else 0.0

    return {
        "n": n, "p": p, "samples": samples,
        "blocked_rate": 1 - len(run) / samples,
        "found_rate": sum(r["result"] != -1 for r in rows) / samples,
        "avg_pops_all": avg("pops", rows), "avg_checks_all": avg("checks", rows),
        "avg_pops_run": avg("pops", run), "avg_checks_run": avg("checks", run),
        "n2": n * n, "eight_n2": 8 * n * n,
    }


def run() -> dict:
    rng = random.Random(1091)
    by_p = [summarize(100, p, 60, rng) for p in (0.1, 0.2, 0.3, 0.4)]
    by_n = [summarize(n, 0.3, 60, rng) for n in (20, 40, 60, 80, 100)]
    best = traced_counts([[1, 0], [0, 0]])
    assert best["early_return"] == 1 and best["built_table"] == 0 and best["pops"] == 0
    return {"by_p": by_p, "by_n": by_n, "best_example": best}


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    res = run()
    path = write_json(out / "case_counts.json", res)
    print("p 變化（n = 100，每個 p 60 組）：")
    for r in res["by_p"]:
        print(f"  p={r['p']}: 一開始就被擋 {r['blocked_rate']:.0%}  走得到 {r['found_rate']:.0%}  "
              f"平均取出（有搜尋）{r['avg_pops_run']:.0f} = {r['avg_pops_run'] / r['n2']:.2f} n²")
    print("n 變化（p = 0.3，每個 n 60 組）：")
    for r in res["by_n"]:
        print(f"  n={r['n']}: 平均取出（有搜尋）{r['avg_pops_run']:.0f} = {r['avg_pops_run'] / r['n2']:.2f} n²  "
              f"平均檢查 {r['avg_checks_run']:.0f} = {r['avg_checks_run'] / r['n2']:.2f} n²")
    print("寫入：", path)


if __name__ == "__main__":
    main()
