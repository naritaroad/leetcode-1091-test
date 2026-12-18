# 實驗方法

7 個實驗都從 repo 根目錄執行，預設輸出到 `data/`，加 `--out 資料夾` 可以改輸出位置。每支程式裡都有 `assert`，數字不合理（例如超過理論上限、答案和 BFS 主解不同）會直接停下來，不會寫出錯誤的資料。

結果數字見 [results.md](results.md)，JSON 欄位見 [data-format.md](data-format.md)。

## 共用的定義

| 名詞 | 意思 |
|---|---|
| 長度、答案 | 最短路徑經過的格數，起點和終點都算；走不到是 −1 |
| 取出（pops） | 從列隊（queue）或優先列隊拿出一格、檢查它的鄰居。終點被取出時也算一次。代表時間 |
| 展開（expanded） | 和取出同義，A* 的文獻習慣說展開 |
| 檢查鄰居（checks） | 每次取出會看 8 個方向，每看一個方向算一次，所以最多是取出次數的 8 倍 |
| 同時存放（peak） | 搜尋過程中，同一時間存著的格子數最大值（列隊＋標記），代表空間 |
| 爆掉 | 取出次數超過 200 萬次（`CAP = 2_000_000`）還沒結束，強制停下 |

### 方格

[`experiments/grids.py`](../experiments/grids.py) 產生實驗 1、3、4、5、7 用的方格：

- `open_grid(n)`：全空方格，最短路徑是對角線，長度 n。
- `random_grid(n, p, seed)`：每格各自有 p 的機率是牆，起點和終點強制留空。`seed` 預設等於 n，所以「n = 100、30% 是牆」永遠是同一張圖。
- `serpentine(n)`：蛇形走道。每隔一列一道整列的牆，缺口左右交錯，8 個方向也鑽不過去；n = 100 時最短路徑 4,854 格。
- `wall_goal(grid)`：把終點的三個鄰居改成牆。終點本身是 0，但走不到，BFS 要把所有走得到的格子都處理完才知道，是最壞情況。

實驗 2 的隨機方格另外產生（起點、終點也隨機），原因見下面。

### 怎麼數執行次數

實驗 1、2 不另外寫一份加了計數器的 BFS，而是用 `sys.settrace` 追蹤 `src/solution.py` 裡真正的 `shortest_path_bfs`，數其中幾行實際執行了幾次（[`experiments/line_trace.py`](../experiments/line_trace.py)）：

| 名稱 | 數的那一行 | 意思 |
|---|---|---|
| `early_return` | `return -1  # 一定走不到` | 起點或終點是牆，直接回傳 |
| `built_table` | `dist = [[0] * n for _ in range(n)]` | 建 n × n 距離表 |
| `pops` | `r, c = queue.popleft()` | 取出一格 |
| `checks` | `nr, nc = r + dr, c + dc` | 檢查一個鄰居 |
| `enqueues` | `queue.append((nr, nc))` | 新格子放進列隊 |

行號是用程式內容找出來的，改註解或排版不會數錯行；如果某段文字在函式裡出現不只一次，程式會停下來。

## 實驗 1：時間複雜度實測

- 程式：[`experiments/complexity_counts.py`](../experiments/complexity_counts.py)
- 輸出：`data/complexity_counts.json`
- 問題：BFS 的實際工作量有沒有超過理論上限？

n = 10、20、…、100，每個 n 跑兩種方格：全空方格（`all_zero`）和終點被圍住的最壞情況（`worst`）。每次記錄取出、檢查鄰居、放進列隊的次數，並檢查：

- 取出 ≤ n²、放進列隊 ≤ n²：每格最多進列隊一次，也最多取出一次。
- 檢查鄰居 ≤ 8n²：每次取出看 8 個方向。
- 全空方格的答案是 n，最壞情況的答案是 −1。

## 實驗 2：最好、最壞、平均情況

- 程式：[`experiments/average_case.py`](../experiments/average_case.py)
- 輸出：`data/case_counts.json`
- 問題：隨機的輸入平均要處理多少格？

平均情況一定要先講好「輸入從哪裡來」。這裡的假設是：每一格各自有 p 的機率是牆，起點和終點也一樣隨機。所以有一部分方格一開始就被擋住，在第一個 `if` 直接回傳 −1（最好情況，O(1)）。

- `by_p`：n = 100，p = 0.1、0.2、0.3、0.4，每個 p 60 組。
- `by_n`：p = 0.3，n = 20、40、60、80、100，每個 n 60 組。
- `best_example`：`[[1, 0], [0, 0]]`，檢查最好情況真的不建表、不取出任何格子。

亂數種子固定是 1091。`by_p` 和 `by_n` 共用同一個亂數產生器，先跑 `by_p` 再跑 `by_n`，順序換了數字就會不同。

平均值分兩種：`_all` 把所有方格都算進去；`_run` 只算真的開始搜尋的方格（起點、終點都不是牆）。報告裡「平均取出約 0.67 n²」是 `by_n` 五個 n 的 `avg_pops_run / n²` 平均（0.676、0.651、0.700、0.656、0.657）。

## 實驗 3：BFS 與 A* 展開幾格

- 程式：[`experiments/bfs_vs_astar.py`](../experiments/bfs_vs_astar.py)
- 輸出：`data/bfs_vs_astar.json`
- 問題：加上「離終點還有多遠」的估計後，少展開多少格？

用 `bfs_trace` 和 `astar_trace`（`src/solution.py`）在 5 張方格上各跑一次，記錄展開順序、每格距離、一條最短路徑。兩者的長度必須相同，否則程式停下。

A* 的優先列隊用 `(f, h, 放入順序)` 排序：f 相同時先展開 h 較小（離終點較近）的格子，再相同就先進先出。h 是 Chebyshev 距離 max(|Δ列|, |Δ欄|)；可以斜走、每步成本 1 時，它不會高估，相鄰兩格的值也最多差 1（consistent），所以 A* 第一次取出某格時，那格的距離就是最短。這兩個性質在 `tests/test_solution.py` 的 `test_chebyshev_is_admissible_and_consistent` 裡檢查。

方向的順序（`DIRECTIONS`）固定，展開順序每次都一樣。最短路徑可能不只一條，方向順序只決定記錄下來的是哪一條，不影響長度。

## 實驗 4：丟掉較早的標記

- 程式：[`experiments/forget_marks.py`](../experiments/forget_marks.py)
- 輸出：`data/forget_marks.json`
- 問題：BFS 一定要記住每一格「走過了沒」嗎？

在 n = 100 的空方格、30% 是牆的隨機方格、蛇形走道上比較 4 種做法：

| 代號 | 做法 |
|---|---|
| `full` | 完整標記：`src/solution.py` 的寫法，走過的格子永遠記住 |
| `keep2` | 只記住目前層和下一層 |
| `keep3` | 記住上一層、目前層、下一層（Zhou & Hansen, 2006, §3.4 的 layered duplicate detection） |
| `none` | 完全不標記 |

為什麼 3 層就夠：8 方向、可以來回走的方格是無向圖，第 d 層格子的鄰居只可能在第 d − 1、d、d + 1 層，往回走一定落在上一層。只留 2 層時，上一層的格子會被當成新格子放回去，像回音一樣越疊越多。

程式檢查兩件事：沒爆掉的做法，答案一定和主解相同；`keep3` 的取出次數一定和 `full` 相同。另外記錄 `keep2` 在空方格 n = 20、50、100 的取出次數，看它成長得多快。

## 實驗 5：剪枝＋只留 3 層

- 程式：[`experiments/heuristic_keep3.py`](../experiments/heuristic_keep3.py)
- 輸出：`data/heuristic_keep3.json`
- 問題：只留 3 層省了空間但沒省時間；再加上 A* 的估計來剪枝，能不能兩者都省？

剪枝的規則：新格子的 f = g + h 超過上界 U 就不放進下一層（g 是層數，h 是 Chebyshev 距離）。只要 U ≥ 真正的答案，最短路徑上的格子都不會被剪掉。這是 Zhou & Hansen (2006) 的 breadth-first branch-and-bound。

比較 11 種做法（代號見 [data-format.md](data-format.md#heuristic_keep3json)），重點是：

- `astar`：A* 完整標記，當作時間的基準。
- `prune_keep3_Ustar`：U 剛好等於答案的理想情況（實際上不可能事先知道答案）。
- `iter_*`：不知道答案時，U 從 n 開始，找不到就加大重跑。`iter_minf` 每輪把 U 設成上一輪被剪掉的最小 f，就是同一篇論文的 BFIDA*。
- `astar_no_done`：A* 丟掉「已展開」集合，看不標記的 A* 會怎樣。

方格有三組：n = 100 的三種方格（`main_n100`）、同樣三種但終點被圍住（`unreachable_n100`）、以及 30% 是牆的隨機方格在 n = 20、50、100 各取 30 張走得到的（`random_avg`，seed 從 1 往上找，走不到的跳過並記錄下來）。

`peak` 的算法是把各容器的長度直接相加。A* 的 `g` 表其實已包含展開過的格子，所以 `peak` 會把它們算兩次；另外記了一個 `peak_no_double`（heap＋g 表）不重複算。BFS 完整標記把列隊裡的格子也算兩次，是同一種算法，所以兩邊可以互相比較。

這個實驗要跑約 7 分鐘，主要花在「爆掉」的做法跑滿 200 萬次。`sec` 欄位是執行秒數，每次都不同。

## 實驗 6：空曠方格＋中央一塊障礙

- 程式：[`experiments/single_obstacle.py`](../experiments/single_obstacle.py)
- 輸出：`data/single_obstacle.json`
- 問題：路上只有一塊大障礙時，A* 和「剪枝＋只留 3 層」表現如何？

方格是實驗 3「繞過中央障礙」按比例放大：n × n 的空方格，中間一塊正方形的牆，範圍是第 ⌊5n/16⌋ 到 ⌊11n/16⌋ − 1 列（欄也一樣）。n = 16 時是第 5–10 列，n = 100 時是第 31–67 列。

用實驗 5 的 `run_all` 跑全部做法，只存四種：BFS 完整標記、A*、BFS 只留 3 層、剪枝＋只留 3 層（U = n、n + 1、n + 2、n + 4…逐輪重跑）。量測定義和實驗 5 相同。

## 實驗 7：50 × 50 的逐輪加大上界

- 程式：[`experiments/big_demo.py`](../experiments/big_demo.py)
- 輸出：`data/big_demo.json`
- 問題：不知道答案時，剪枝＋只留 3 層在隨機方格和迷宮上要跑幾輪、存多少格？

報告裡 50 × 50 循環動畫旁的數字來自這個實驗；這裡只做計算，不畫動畫。

- 隨機方格：`random_grid(50, 0.30, seed)`，seed 從 50 開始往上找第一個走得到終點的（結果是 50）。
- 迷宮：25 × 25 個房間放在偶數座標，用深度優先挖通道（seed = 7），走道寬 1 格。8 方向斜走只能繞過轉角，不會穿牆。終點 (49, 49) 打開，從 (48, 48) 斜走一步就到。

U 從 n 開始，找不到就 U = n + 1、n + 2、n + 4…重跑；某一輪沒剪掉任何格子還找不到，就是走不到。每一層的規則和 `layered.shortest_path_bfbnb` 相同，最後的答案會和 `shortest_path_bfs`、`shortest_path_bfbnb(grid, U)` 對答案。

`stored` 的算法和實驗 5 的 `peak` 不同：這裡是每一層結束時「上一層＋目前層＋下一層」的格數，取各輪各層的最大值。

## 測試

`tests/` 共 55 項，`python -X utf8 -m pytest -v` 一次跑完。

| 檔案 | 項數 | 內容 |
|---|---|---|
| `test_solution.py` | 9 | 題目的 3 個範例 × 3 種寫法（BFS、A*、LeetCode 介面） |
| | 24 | 8 種邊界情況 × 3 種寫法：n = 1、起點或終點是牆、整排牆、斜角牆圍住、只能斜穿縫、3 × 3 全空 |
| | 1 | 輸入方格不會被改動 |
| | 5 | 100 × 100 大圖：全空、終點是牆、中間整列牆、蛇形迷宮，以及 120 次搜尋的計時 |
| | 1 | 1,506 組隨機方格（含 6 組 100 × 100），BFS、A*、參考解三方對答案，並檢查路徑合法 |
| | 5 | Chebyshev 距離不高估、具一致性（4 種 n），A* 在空方格上展開得比 BFS 少 |
| `test_layered.py` | 10 | `layered.py` 兩種寫法和 BFS 主解對答案：6 個範例、600 組隨機方格、3 種 n = 100 方格 |

參考解 `reference_length` 刻意用和 BFS 完全不同的方法：反覆讓每一格的距離 = min(自己, 鄰居 + 1)，直到沒有變化為止。很慢，不用列隊，正好拿來對答案。

報告引用的「45 passed」是 `test_solution.py` 的 45 項，原始輸出存在 [`data/test_results.txt`](../data/test_results.txt)。
