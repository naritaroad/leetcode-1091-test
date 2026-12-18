<p align="center">
  <img src="assets/banner.svg" alt="LeetCode 1091 Shortest Path in Binary Matrix：BFS 在方格上一層一層擴散，金色線是最短路徑" width="100%">
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab?logo=python&logoColor=white">
  <img alt="tests: 55 passed" src="https://img.shields.io/badge/tests-55%20passed-22c55e">
  <img alt="experiments: 7" src="https://img.shields.io/badge/experiments-7%20reproducible-6366f1">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-f59e0b"></a>
</p>

# LeetCode 1091 實驗程式與數據

「高等演算法」期末報告〈如何避開障礙走最短的路：二進制矩陣中的最短路徑〉用到的程式、測試和實驗數據都放在這裡。

報告裡每一個自己量出來的數字，都能在 [`data/`](data/) 找到原始資料，也都能用 [`experiments/`](experiments/) 的程式重新算出來。`python experiments/run_all.py --check` 會把 7 個實驗全部重跑一次，再和 `data/` 逐欄比對；除了執行秒數，其餘數字必須完全相同。

## 題目

給一個 n × n 的 0／1 方格（1 ≤ n ≤ 100），0 是路、1 是牆。從左上角 (0, 0) 走到右下角 (n − 1, n − 1)，每一步可以往 8 個方向走（上下左右加 4 個斜角），只能踩 0。回傳最短路徑經過的格數（起點和終點都算），走不到就回傳 −1。

題目出處：[LeetCode 1091. Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/description/)

## 解法摘要

| 做法 | 程式 | 時間 | 空間 | 說明 |
|---|---|---|---|---|
| BFS（主解） | [`src/solution.py`](src/solution.py) `shortest_path_bfs` | O(n²) | O(n²) | 用列隊（queue）一層一層往外擴散，第一次取出終點時的距離就是答案 |
| A*（對照） | [`src/solution.py`](src/solution.py) `shortest_path_astar` | 最壞 O(n² log n) | O(n²) | 優先列隊依 f = g + h 取格子，h 用 Chebyshev 距離 max(\|Δ列\|, \|Δ欄\|) |
| 只留 3 層標記 | [`src/layered.py`](src/layered.py) `shortest_path_keep3` | O(n²) | 三層的寬度 | Zhou & Hansen (2006) 的 layered duplicate detection |
| 剪枝＋只留 3 層 | [`src/layered.py`](src/layered.py) `shortest_path_bfbnb` | — | 三層的寬度 | breadth-first branch-and-bound：f 超過上界的格子不放進下一層 |
| C++ 版 BFS | [`cpp/solution.cpp`](cpp/solution.cpp) | O(n²) | O(n²) | 可直接提交 LeetCode；[`cpp/verify.py`](cpp/verify.py) 用 3,004 組隨機方格交叉驗證 |

## 主要結果

| 實驗 | 結果 |
|---|---|
| 時間複雜度實測 | n = 100 最壞情況檢查鄰居 79,968 次，上限 8n² = 80,000 次；n = 10～100 都在上限以下 |
| 平均情況 | p = 0.3 的隨機方格，平均取出約 0.67 n² 格（n = 20～100 依序 0.68、0.65、0.70、0.66、0.66） |
| 正確性測試 | 45 項全部通過，含 1,506 組隨機方格和參考解對答案；120 次 100 × 100 搜尋共 0.57 秒 |
| BFS 與 A* | 16 × 16 方格：BFS 展開 220 格、A* 展開 67 格，路徑都是 22 格；5 × 5 方格：22 格對 9 格，路徑 7 格 |
| 省空間的標記 | n = 100 空方格：只留 3 層時同時存放 788 格（完整標記 10,201 格），取出次數不變；只留 2 層會回頭重走 |
| 剪枝＋只留 3 層 | n = 100 隨機方格 30 張平均：BFS 取出 6,989 次、存放 6,998 格；A* 1,178 次、2,878 格；只留 3 層 6,989 次、536 格；剪枝＋只留 3 層、不知道答案時 2,521 次、105 格 |
| 中央一塊障礙 | n = 100：BFS 取出 8,631 次、A* 2,333 次；剪枝＋只留 3 層要 8 輪、11,494 次，但只存 464 格 |
| 50 × 50 示範 | 隨機方格 5 輪、取出 700 次、最多存 42 格；迷宮 10 輪、取出 1,303 次、最多存 25 格 |

完整的表格與解讀見 [docs/results.md](docs/results.md)。

## 快速開始

需要 Python 3.10 以上。演算法本身只用標準函式庫，跑測試要裝 pytest。

```powershell
git clone https://github.com/naritaroad/leetcode-1091-test.git
cd leetcode-1091-test
python -m pip install -r requirements.txt
```

跑測試（55 項：`test_solution.py` 45 項、`test_layered.py` 10 項）：

```powershell
python -X utf8 -m pytest -v
```

重跑全部實驗並和 `data/` 比對（約 8 分鐘，大部分時間花在實驗 5）：

```powershell
python -X utf8 experiments/run_all.py --check
```

只跑一個實驗，輸出到別的資料夾、不覆寫 `data/`：

```powershell
python -X utf8 experiments/complexity_counts.py --out out
```

> Windows 的命令列預設是 cp950，程式會印出中文，所以指令都加上 `-X utf8`。macOS、Linux 可以省略。

## 實驗一覽

| # | 程式 | 輸出 | 問的問題 | 時間 |
|---|---|---|---|---|
| 1 | [`complexity_counts.py`](experiments/complexity_counts.py) | [`complexity_counts.json`](data/complexity_counts.json) | 實際執行次數有沒有超過 n²、8n² 的上限？ | 約 2 秒 |
| 2 | [`average_case.py`](experiments/average_case.py) | [`case_counts.json`](data/case_counts.json) | 隨機方格平均要處理多少格？ | 約 30 秒 |
| 3 | [`bfs_vs_astar.py`](experiments/bfs_vs_astar.py) | [`bfs_vs_astar.json`](data/bfs_vs_astar.json) | A* 比 BFS 少展開多少格？ | 1 秒內 |
| 4 | [`forget_marks.py`](experiments/forget_marks.py) | [`forget_marks.json`](data/forget_marks.json) | 丟掉較早的標記，時間、空間、答案會怎樣？ | 約 20 秒 |
| 5 | [`heuristic_keep3.py`](experiments/heuristic_keep3.py) | [`heuristic_keep3.json`](data/heuristic_keep3.json) | 剪枝＋只留 3 層，能不能同時省時間和空間？ | 約 7 分鐘 |
| 6 | [`single_obstacle.py`](experiments/single_obstacle.py) | [`single_obstacle.json`](data/single_obstacle.json) | 空曠方格中間一塊障礙時，四種做法差多少？ | 約 10 秒 |
| 7 | [`big_demo.py`](experiments/big_demo.py) | [`big_demo.json`](data/big_demo.json) | 50 × 50 隨機方格與迷宮，逐輪加大上界要跑幾輪？ | 1 秒內 |

時間是在 Windows 電腦上用 Python 3.10 量的，只供參考。每個實驗的做法、量測定義和檢查條件見 [docs/experiments.md](docs/experiments.md)，JSON 欄位說明見 [docs/data-format.md](docs/data-format.md)。

## 目錄結構

```text
leetcode-1091-test/
├── src/
│   ├── solution.py         BFS 主解、A* 對照、記錄展開過程的 bfs_trace／astar_trace
│   └── layered.py          只留 3 層標記、剪枝＋只留 3 層
├── tests/
│   ├── test_solution.py    45 項：官方範例、邊界情況、100 × 100 大圖、隨機對答案、啟發函數性質
│   └── test_layered.py     10 項：layered.py 和 BFS 主解對答案
├── experiments/            7 個實驗與共用模組（common、grids、line_trace），run_all.py 一次跑完
├── data/                   實驗輸出的 JSON，以及報告當時的測試輸出 test_results.txt
├── cpp/                    C++ 版 BFS 與交叉驗證腳本
├── docs/                   實驗方法、結果、資料格式
└── assets/                 README 橫幅與產生它的程式
```

## 可重現性

- 所有隨機方格都用固定的亂數種子（`random.Random(1091)`、`random.Random(n)` 等），每次產生的方格都一樣。
- 計數實驗（1、2）不是另寫一份加計數器的程式，而是用 `sys.settrace` 數 `src/solution.py` 裡真正提交的那段 BFS 每一行執行了幾次（[`experiments/line_trace.py`](experiments/line_trace.py)）。
- `data/` 裡的 JSON 就是報告用的那一份。在 Python 3.10.9（Windows）上重跑，7 個檔案都和報告的數字完全一致。唯一的差別是 `big_demo.json`：報告那份另有動畫的畫面數與檔案大小（`frames`、`stride`、`kb`），這裡只做計算、不畫動畫，所以沒有這三個欄位。
- 例外是執行時間：`heuristic_keep3.json` 的 `sec` 欄位和測試輸出裡的 0.57 秒、15.9 秒，換一台電腦或重跑一次都會不同，`--check` 不比對這些欄位。
- [`data/test_results.txt`](data/test_results.txt) 是報告當時 `pytest -v -s` 的原始輸出。當時的測試檔放在報告資料夾的 `code/` 底下，所以測試名稱開頭是 `code/test_solution.py`；檔案裡的本機路徑已經換成 `<python.exe>`、`<報告資料夾>`。

## C++ 版本

[`cpp/solution.cpp`](cpp/solution.cpp) 是同一個 BFS 的 C++17 寫法，`Solution` 類別可以直接貼到 LeetCode。不帶參數執行會跑 8 個內建範例；`--stdin` 模式給 [`cpp/verify.py`](cpp/verify.py) 大量比對用。

```powershell
# 在 Visual Studio 的 x64 Native Tools 命令列
cl /std:c++17 /EHsc /O2 /utf-8 cpp\solution.cpp
.\solution.exe
python -X utf8 cpp\verify.py .\solution.exe
```

`verify.py` 產生 3,004 組隨機方格（含 4 組 100 × 100），用反覆鬆弛法算參考答案再逐一比對，結果是 0 組不一致（MSVC 編譯，2026-12-18 重跑）。

## 參考文獻

1. Lee, C. Y. (1961). An algorithm for path connections and its applications. *IEEE Transactions on Electronic Computers, EC-10*(3), 346–365. https://doi.org/10.1109/TEC.1961.5219222
2. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics, 4*(2), 100–107. https://doi.org/10.1109/TSSC.1968.300136
3. Korf, R. E., Zhang, W., Thayer, I., & Hohwald, H. (2005). Frontier search. *Journal of the ACM, 52*(5), 715–748. https://doi.org/10.1145/1089023.1089024
4. Zhou, R., & Hansen, E. A. (2006). Breadth-first heuristic search. *Artificial Intelligence, 170*(4–5), 385–408. https://doi.org/10.1016/j.artint.2005.12.002
5. Harabor, D., & Grastien, A. (2011). Online graph pruning for pathfinding on grid maps. *Proceedings of the AAAI Conference on Artificial Intelligence, 25*(1), 1114–1119. https://doi.org/10.1609/aaai.v25i1.7994

## 授權

以 [MIT License](LICENSE) 釋出。題目敘述的著作權屬於 LeetCode，本 repo 只放自己寫的程式與量測結果。
