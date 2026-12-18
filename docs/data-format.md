# 資料格式

`data/` 底下的檔案都是 UTF-8。座標一律是 (列, 欄)，從 0 開始；方格裡 0 是路、1 是牆。長度、答案都是「經過的格數」，起點算 1，走不到是 −1。

| 檔案 | 產生它的程式 |
|---|---|
| `complexity_counts.json` | `experiments/complexity_counts.py` |
| `case_counts.json` | `experiments/average_case.py` |
| `bfs_vs_astar.json` | `experiments/bfs_vs_astar.py` |
| `forget_marks.json` | `experiments/forget_marks.py` |
| `heuristic_keep3.json` | `experiments/heuristic_keep3.py` |
| `single_obstacle.json` | `experiments/single_obstacle.py` |
| `big_demo.json` | `experiments/big_demo.py` |
| `test_results.txt` | 報告當時的 `pytest -v -s tests/test_solution.py` 輸出（純文字） |

## complexity_counts.json

陣列，每個元素是一次執行：

| 欄位 | 型別 | 說明 |
|---|---|---|
| `n` | int | 方格邊長（10、20、…、100） |
| `case` | str | `all_zero` 全空方格；`worst` 終點三個鄰居是牆 |
| `pops` | int | 取出次數 |
| `checks` | int | 檢查鄰居次數 |
| `enqueues` | int | 放進列隊次數（起點不算，它在建列隊時就放進去） |
| `n2`、`eight_n2` | int | n² 與 8n²，方便畫上限線 |

## case_counts.json

```text
{
  "by_p":  [ 統計, … ],     n = 100，p = 0.1～0.4
  "by_n":  [ 統計, … ],     p = 0.3，n = 20～100
  "best_example": { … }     [[1, 0], [0, 0]] 的單次計數
}
```

「統計」的欄位：

| 欄位 | 說明 |
|---|---|
| `n`、`p`、`samples` | 方格邊長、每格是牆的機率、組數（60） |
| `blocked_rate` | 起點或終點是牆、一開始就回傳的比例 |
| `found_rate` | 答案不是 −1 的比例 |
| `avg_pops_all`、`avg_checks_all` | 所有方格的平均取出、檢查次數（被擋的算 0） |
| `avg_pops_run`、`avg_checks_run` | 只算真的開始搜尋的方格 |
| `n2`、`eight_n2` | n² 與 8n² |

`best_example` 的欄位是 `early_return`、`built_table`、`pops`、`checks`（各行執行次數）與 `result`（回傳值）。

## bfs_vs_astar.json

```text
{ "scenes": [ 方格, … ] }
```

| 欄位 | 說明 |
|---|---|
| `id`、`name` | 方格代號與中文名稱 |
| `n`、`grid` | 邊長與方格本身 |
| `summary` | `length`、`bfs_expanded`、`astar_expanded`：最短長度與兩者展開的格數 |
| `bfs`、`astar` | 兩種做法的完整紀錄，欄位如下 |

| 欄位 | 說明 |
|---|---|
| `length` | 最短長度 |
| `expanded` | 展開順序，`[列, 欄]` 的陣列 |
| `discovered` | 和 `expanded` 一一對應：展開那一格時新發現的格子 |
| `dist` | `"列,欄"` → 距離（格數）。BFS 是所有被發現的格子；A* 是 g 值表 |
| `path` | 一條最短路徑，含起點和終點 |

## forget_marks.json

```text
{
  "n": 100,
  "cap": 2000000,
  "grids": {
    "空方格" | "隨機 30% 是牆" | "蛇形走道": {
      "answer": 主解的答案,
      "rows": { "full" | "keep2" | "keep3" | "none": { "answer", "pops", "peak" } }
    }
  },
  "keep2_growth": { "20": 取出次數, "50": …, "100": … }
}
```

`answer` 是 `null` 表示爆掉（取出超過 `cap` 次）。`pops` 是取出次數，`peak` 是同時存放的格子數最大值。

## heuristic_keep3.json

```text
{
  "cap": 2000000,
  "methods": { 代號: 中文說明 },
  "main_n100":        { 方格名稱: { "answer", "rows": { 代號: 結果 } } },
  "unreachable_n100": { 方格名稱: { "answer", "reachable_cells", "rows": { 代號: 結果 } } },
  "random_avg": {
    "20" | "50" | "100": {
      "seeds_used": [ … ], "seeds_skipped_unreachable": [ … ], "avg_answer",
      "avg": { 代號: { "blowups", "pops", "peak", "rounds"? } }
    }
  }
}
```

做法代號：

| 代號 | 做法 |
|---|---|
| `bfs_full` | BFS 完整標記 |
| `bfs_keep3` | BFS 只留 3 層 |
| `astar` | A* 完整標記（Chebyshev） |
| `prune_full_Ustar` | BFS＋剪枝＋完整標記（U = 答案） |
| `prune_keep3_Ustar` | BFS＋剪枝＋留 3 層（U = 答案，理想） |
| `prune_keep3_Uopen` | BFS＋剪枝＋留 3 層（U = 可走格數，一定夠大） |
| `iter_inc1` | 剪枝＋留 3 層，找不到就 U ← U + 1 重跑 |
| `iter_dbl` | 剪枝＋留 3 層，找不到就 U ← 2U 重跑 |
| `iter_slack` | 剪枝＋留 3 層，U = n + 1、n + 2、n + 4、n + 8… |
| `iter_minf` | 剪枝＋留 3 層，U ← 上一輪被剪掉的最小 f（BFIDA*） |
| `astar_no_done` | A* 丟掉 done 集合 |

「結果」的欄位（依做法不同，有些欄位只有部分做法有）：

| 欄位 | 說明 |
|---|---|
| `answer` | 回傳的長度；−1 確定走不到；`null` 爆掉 |
| `pops` | 真正展開的次數；重跑的做法是各輪加總 |
| `peak` | 同時存放的格子數最大值；重跑的做法取各輪最大值 |
| `sec` | 執行秒數，每次不同，`run_all.py --check` 不比對 |
| `peak_no_double` | 只有 `astar`：heap＋g 表，不重複算已展開的格子 |
| `heap_pops` | A* 從 heap 拿出的次數，含跳過的舊項目 |
| `min_pruned_f`、`pruned` | 只有單輪剪枝：被剪掉的最小 f、剪枝次數（同一格被剪多次會算多次） |
| `rounds`、`final_U` | 只有重跑的做法：跑了幾輪、最後一輪的 U |

`rows` 裡某個做法是 `null`，表示那個做法在這張方格上沒有意義（走不到時「U = 答案」無從設定）。

`random_avg` 的 `avg` 只平均沒爆掉的方格，`blowups` 是爆掉的張數；全部爆掉時 `pops`、`peak` 是 `null`。

## single_obstacle.json

```text
{
  "16" | "100": {
    "answer": 最短長度,
    "open_cells": 可走的格數,
    "block": [第一列, 最後一列],        障礙的範圍（欄的範圍相同）
    "rows": { "bfs_full" | "astar" | "bfs_keep3" | "iter_slack": { "pops", "peak", "rounds" } }
  }
}
```

做法代號和 `heuristic_keep3.json` 相同；`rounds` 只有 `iter_slack` 有值，其餘是 `null`。

## big_demo.json

```text
{ "random": 結果, "maze": 結果 }
```

| 欄位 | 說明 |
|---|---|
| `n` | 方格邊長（50） |
| `answer` | 最短長度 |
| `rounds`、`U` | 跑了幾輪、每一輪的上界 |
| `pops` | 各輪取出次數加總 |
| `final_pops` | 最後一輪（找到答案那輪）的取出次數 |
| `stored` | 各輪各層結束時「上一層＋目前層＋下一層」格數的最大值 |
| `open_cells` | 可走的格數 |
| `bfs_pops` | BFS 完整標記的取出次數，對照用 |
| `seed` | 只有 `random`：用到的亂數種子 |

報告資料夾裡的同名檔案另有 `frames`、`stride`、`kb`，是動畫的畫面數、抽樣間隔、GIF 大小；這裡不畫動畫，所以沒有。

## test_results.txt

報告當時在報告資料夾執行 `pytest -v -s` 的原始輸出，測試名稱開頭是當時的路徑 `code/test_solution.py`（現在是 `tests/test_solution.py`）。為了不公開本機路徑，`<python.exe>` 與 `<報告資料夾>` 是事後替換的，其餘內容沒有更動。
