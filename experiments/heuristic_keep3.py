"""實驗 5：BFS＋Chebyshev 剪枝＋只留 3 層標記，和 A* 比較（輸出 data/heuristic_keep3.json）。

文獻上相近的做法是 Breadth-First Heuristic Search（BFHS，Zhou & Hansen）：
照 BFS 一層一層展開，只留最近幾層的標記，再用上界 U 剪掉 g + h > U 的格子。
不知道 U 時，一輪找不到就加大 U 重跑；「下一輪 U = 本輪被剪掉的最小 f」
就是同一篇提出的 Breadth-First Iterative-Deepening A*（BFIDA*）。

量測定義（和 forget_marks.py 相同）
  pops     從列隊取出、真正展開的次數（時間的代表）；終點被取出時也算一次。
           重跑的做法把每一輪的 pops 加總。
  peak     同一時間存放的格子數最大值（空間的代表）。
             BFS 完整標記：列隊長度＋dist 表裡已標記的格數（forget_marks.bfs_full）
             BFS 分層：目前層＋下一層＋還記得的層（forget_marks.bfs_layers 的算法）
             A* 完整標記：heap 長度（含延遲刪除留下的舊項目）＋g 表格數＋done 集合格數，
                         在每次 heappop 之前量。g 表裡其實已包含 done 的格子，
                         所以這個算法會把已展開的格子算兩次（和 BFS 完整標記
                         把列隊裡的格子也算兩次是同一種「各容器長度相加」的算法）。
                         另外記一個 peak_no_double＝heap＋g，不重複算 done。
             A* 丟掉 done：heap 長度＋g 表格數（g 表只留還在 open 的格子）。
           重跑的做法取各輪 peak 的最大值。
  answer   回傳的最短長度（格數，起點算 1）；-1 表示確定走不到；
           None 表示取出次數超過 CAP（爆掉）。

g 與 h 的單位
  g = 這格所在的層數（從起點到這格經過的格數，起點 = 1）
  h = solution.chebyshev(r, c, n)，還至少要走幾步
  f = g + h = 經過這格的路徑「至少」有幾格；f > U 就剪掉。

方格：n = 100 的空方格、隨機 30% 是牆（seed = n）、蛇形走道；
另外對隨機 30% 是牆的方格做 n = 20、50、100 各 30 個走得到的 seed 的平均；
以及把終點三個鄰居都改成牆（走不到）的情況。

欄位 sec 是執行秒數，每台電腦、每次執行都不同；其他欄位固定可重現。

執行（在 repo 根目錄，約需一兩分鐘）：
    python -X utf8 experiments/heuristic_keep3.py [--out 資料夾]
輸出 heuristic_keep3.json，並印出比較表。
"""
from __future__ import annotations

import heapq
import time
from collections import deque

from common import out_dir_from_args, write_json  # 先 import：把 src/ 加進 sys.path

import solution  # noqa: E402
from forget_marks import CAP, bfs_full, bfs_layers, nbrs
from grids import open_grid, random_grid, serpentine, wall_goal

cheb = solution.chebyshev
SEEDS_WANTED = 30          # 每個 n 要收集幾個「走得到終點」的隨機方格


# --------------------------------------------------------------------------
# A*（完整標記）與 A* 丟掉 done 集合
# --------------------------------------------------------------------------

def astar_full(grid, cap=CAP):
    """和 solution.shortest_path_astar 同一個寫法（排序鍵 (f, h, 放入順序)、延遲刪除），
    另外記錄 pops（真正展開次數，不含跳過的舊項目）、heap_pops（含舊項目）與 peak。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return {"answer": -1, "pops": 0, "peak": 0, "peak_no_double": 0, "heap_pops": 0}
    goal = (n - 1, n - 1)
    g = {(0, 0): 1}
    h0 = cheb(0, 0, n)
    heap = [(1 + h0, h0, 0, (0, 0))]
    order = 0
    done = set()
    pops = heap_pops = peak = peak2 = 0
    ans = -1
    while heap:
        peak = max(peak, len(heap) + len(g) + len(done))   # 各容器長度相加
        peak2 = max(peak2, len(heap) + len(g))              # 不重複算 done
        _, _, _, cell = heapq.heappop(heap)
        heap_pops += 1
        if cell in done:                                    # 舊的重複項目，不算展開
            continue
        done.add(cell)
        pops += 1
        if cell == goal:
            ans = g[cell]
            break
        if pops > cap:
            ans = None
            break
        for nb in nbrs(grid, *cell):
            if nb in done:
                continue
            ng = g[cell] + 1
            if ng < g.get(nb, n * n + 1):
                g[nb] = ng
                nh = cheb(nb[0], nb[1], n)
                order += 1
                heapq.heappush(heap, (ng + nh, nh, order, nb))
    return {"answer": ans, "pops": pops, "peak": peak, "peak_no_double": peak2, "heap_pops": heap_pops}


def astar_no_done(grid, cap=CAP):
    """A* 丟掉 done 集合：g 表只記「還在 open 裡」的格子，展開後就把它從 g 表刪掉。

    這樣展開過的格子會被鄰居用更大的 g 再放回 heap（走回頭路），
    A* 仍然正確（樹搜尋版 A*，h 不高估），但同一格可能被展開很多次；
    走不到終點時永遠不會停，只能靠 CAP 截斷。
    舊項目用放入順序辨認：heap 項目的順序號和 best[格子] 不同就是舊的。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return {"answer": -1, "pops": 0, "peak": 0, "heap_pops": 0}
    goal = (n - 1, n - 1)
    h0 = cheb(0, 0, n)
    best = {(0, 0): (1, 0)}                       # 格子 -> (g, 放入順序)，只留 open
    heap = [(1 + h0, h0, 0, 1, (0, 0))]
    order = 0
    pops = heap_pops = peak = 0
    ans = -1
    while heap:
        peak = max(peak, len(heap) + len(best))
        _, _, od, gc, cell = heapq.heappop(heap)
        heap_pops += 1
        if best.get(cell, (None, -1))[1] != od:   # 舊項目
            continue
        del best[cell]                            # 展開後忘掉
        pops += 1
        if cell == goal:
            ans = gc
            break
        if pops > cap:
            ans = None
            break
        ng = gc + 1
        for nb in nbrs(grid, *cell):
            if ng < best.get(nb, (n * n * n, 0))[0]:
                order += 1
                best[nb] = (ng, order)
                nh = cheb(nb[0], nb[1], n)
                heapq.heappush(heap, (ng + nh, nh, order, ng, nb))
    return {"answer": ans, "pops": pops, "peak": peak, "heap_pops": heap_pops}


# --------------------------------------------------------------------------
# BFS＋Chebyshev 剪枝
# --------------------------------------------------------------------------

def bfs_full_pruned(grid, U, cap=CAP):
    """BFS 完整標記（同 bfs_full）＋剪枝：新格子的 f = g + h > U 就不放進列隊。
    用來把「剪枝」和「只留 3 層」兩個效果分開看。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return {"answer": -1, "pops": 0, "peak": 0}
    if 1 + cheb(0, 0, n) > U:
        return {"answer": -1, "pops": 0, "peak": 0}
    dist = [[0] * n for _ in range(n)]
    dist[0][0] = 1
    q = deque([(0, 0)])
    marked = 1
    pops = peak = 0
    while q:
        peak = max(peak, len(q) + marked)
        r, c = q.popleft()
        pops += 1
        if (r, c) == (n - 1, n - 1):
            return {"answer": dist[r][c], "pops": pops, "peak": peak}
        if pops > cap:
            return {"answer": None, "pops": pops, "peak": peak}
        for nr, nc in nbrs(grid, r, c):
            if dist[nr][nc] == 0 and dist[r][c] + 1 + cheb(nr, nc, n) <= U:
                dist[nr][nc] = dist[r][c] + 1
                marked += 1
                q.append((nr, nc))
    return {"answer": -1, "pops": pops, "peak": peak}


def bfhs_keep3(grid, U, cap=CAP):
    """BFS 一層一層做、只留 3 層標記（同 bfs_layers(grid, 3)）＋剪掉 f > U 的格子。

    為什麼只留 3 層還是不會重複：8 方向、可以來回走的方格上，第 d 層格子的鄰居
    只可能在第 d-1、d、d+1 層，所以記住上一層、目前層、正在做的下一層就夠了。
    剪枝不會弄錯答案：最短路徑上的格子，f 從起點到終點不會變大
    （Chebyshev 是 consistent），所以只要 U ≥ 真正的答案，整條最短路徑都不會被剪。
    被剪掉的格子不存起來，之後被別的格子再碰到時會再算一次 f、再剪一次。

    回傳的 min_pruned_f 是本輪被剪掉的格子裡最小的 f（給 BFIDA* 決定下一輪 U），
    pruned 是剪枝次數（同一格被剪多次會算多次）。"""
    n = len(grid)
    res = {"answer": -1, "pops": 0, "peak": 0, "min_pruned_f": None, "pruned": 0}
    if grid[0][0] or grid[n - 1][n - 1]:
        return res
    f0 = 1 + cheb(0, 0, n)
    if f0 > U:
        res.update(min_pruned_f=f0, pruned=1)
        return res
    goal = (n - 1, n - 1)
    layer = [(0, 0)]
    history = deque([set(layer)])        # 上一層與目前層
    d, pops, peak, pruned, minf = 1, 0, 0, 0, None
    while layer:
        nxt, nxt_set = [], set()
        for cell in layer:
            pops += 1
            if cell == goal:
                res.update(answer=d, pops=pops, peak=peak, min_pruned_f=minf, pruned=pruned)
                return res
            if pops > cap:
                res.update(answer=None, pops=pops, peak=peak, min_pruned_f=minf, pruned=pruned)
                return res
            for nb in nbrs(grid, *cell):
                if nb in nxt_set or any(nb in h for h in history):
                    continue
                f = d + 1 + cheb(nb[0], nb[1], n)
                if f > U:
                    pruned += 1
                    minf = f if minf is None else min(minf, f)
                    continue
                nxt_set.add(nb)
                nxt.append(nb)
            peak = max(peak, len(layer) + len(nxt) + sum(len(h) for h in history))
        layer = nxt
        d += 1
        history.append(nxt_set)
        while len(history) > 2:
            history.popleft()
    res.update(pops=pops, peak=peak, min_pruned_f=minf, pruned=pruned)
    return res


def bfhs_iterative(grid, strategy):
    """不知道答案時：U 從 h(起點) + 1 開始（= n，也是任何路徑的最小可能格數），
    一輪找不到就加大 U 重跑。
      inc1  U ← U + 1
      dbl   U ← 2U
      slack U ← n + 1、n + 2、n + 4、n + 8……（把「超出 n 的部分」加倍；
            因為 U 從 n 起跳，直接把 U 加倍一下就跳到 2n，幾乎等於不剪）
      minf  U ← 本輪被剪掉的最小 f（BFIDA*；保證下一輪至少多放進一格）
    本輪找不到、而且沒有剪掉任何格子 → 確定走不到，回傳 -1。
    pops 加總各輪，peak 取各輪最大值；總 pops 超過 CAP 就算爆掉。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return {"answer": -1, "pops": 0, "peak": 0, "rounds": 0, "final_U": None}
    U = U0 = cheb(0, 0, n) + 1
    total = peak = rounds = 0
    while True:
        r = bfhs_keep3(grid, U, cap=CAP - total)
        rounds += 1
        total += r["pops"]
        peak = max(peak, r["peak"])
        if r["answer"] is None:
            return {"answer": None, "pops": total, "peak": peak, "rounds": rounds, "final_U": U}
        if r["answer"] != -1:
            return {"answer": r["answer"], "pops": total, "peak": peak, "rounds": rounds, "final_U": U}
        if r["pruned"] == 0:                 # 沒剪任何格子還找不到：真的走不到
            return {"answer": -1, "pops": total, "peak": peak, "rounds": rounds, "final_U": U}
        if total > CAP:
            return {"answer": None, "pops": total, "peak": peak, "rounds": rounds, "final_U": U}
        if strategy == "inc1":
            U += 1
        elif strategy == "dbl":
            U *= 2
        elif strategy == "slack":
            U = U0 + max(1, 2 * (U - U0))
        else:
            U = r["min_pruned_f"]


# --------------------------------------------------------------------------
# 各做法
# --------------------------------------------------------------------------

def open_cells(grid):
    return sum(row.count(0) for row in grid)


def _wrap(t):
    ans, pops, peak = t
    return {"answer": ans, "pops": pops, "peak": peak}


METHODS = {
    # 名稱: (說明, 函式(grid, ref) -> dict)；ref 只給「U = 答案」的理想做法用
    "bfs_full":   ("BFS 完整標記", lambda g, ref: _wrap(bfs_full(g))),
    "bfs_keep3":  ("BFS 只留 3 層", lambda g, ref: _wrap(bfs_layers(g, 3))),
    "astar":      ("A* 完整標記（Chebyshev）", lambda g, ref: astar_full(g)),
    "prune_full_Ustar":  ("BFS＋剪枝＋完整標記（U = 答案）",
                          lambda g, ref: bfs_full_pruned(g, ref) if ref != -1 else None),
    "prune_keep3_Ustar": ("BFS＋剪枝＋留 3 層（U = 答案，理想）",
                          lambda g, ref: bfhs_keep3(g, ref) if ref != -1 else None),
    "prune_keep3_Uopen": ("BFS＋剪枝＋留 3 層（U = 可走格數，一定夠大）",
                          lambda g, ref: bfhs_keep3(g, open_cells(g))),
    "iter_inc1":  ("BFS＋剪枝＋留 3 層，U 每次 +1", lambda g, ref: bfhs_iterative(g, "inc1")),
    "iter_dbl":   ("BFS＋剪枝＋留 3 層，U 每次加倍", lambda g, ref: bfhs_iterative(g, "dbl")),
    "iter_slack": ("BFS＋剪枝＋留 3 層，U = n + 1, 2, 4, 8…", lambda g, ref: bfhs_iterative(g, "slack")),
    "iter_minf":  ("BFS＋剪枝＋留 3 層，U ← 最小被剪 f（BFIDA*）", lambda g, ref: bfhs_iterative(g, "minf")),
    "astar_no_done": ("A* 丟掉 done 集合", lambda g, ref: astar_no_done(g)),
}


def run_all(grid):
    ref = solution.shortest_path_bfs(grid)
    rows = {}
    for key, (_, f) in METHODS.items():
        t0 = time.perf_counter()
        r = f(grid, ref)
        if r is None:                         # 走不到時「U = 答案」沒有意義
            rows[key] = None
            continue
        r["sec"] = round(time.perf_counter() - t0, 4)
        assert r["answer"] is None or r["answer"] == ref, (key, r["answer"], ref)
        rows[key] = r
    # 已知關係：留 3 層不改變取出次數；U = 答案時剪枝不改變答案
    assert rows["bfs_keep3"]["pops"] == rows["bfs_full"]["pops"]
    return ref, rows


GRIDS = {"空方格": open_grid, "隨機 30% 是牆": random_grid, "蛇形走道": serpentine}


def main_table(n=100):
    out = {}
    for name, make in GRIDS.items():
        ref, rows = run_all(make(n))
        out[name] = {"answer": ref, "rows": rows}
    return out


def unreachable_table(n=100):
    out = {}
    for name, make in GRIDS.items():
        grid = wall_goal(make(n))
        ref, rows = run_all(grid)
        assert ref == -1
        out[name + "（終點被牆圍住）"] = {"answer": ref, "reachable_cells": None, "rows": rows}
    return out


def random_averages(sizes=(20, 50, 100)):
    out = {}
    for n in sizes:
        used, skipped, per = [], [], {k: [] for k in METHODS}
        s = 0
        while len(used) < SEEDS_WANTED:
            s += 1
            grid = random_grid(n, 0.30, seed=s)
            if solution.shortest_path_bfs(grid) == -1:
                skipped.append(s)
                continue
            used.append(s)
            ref, rows = run_all(grid)
            for k, r in rows.items():
                per[k].append(r)
        avg = {}
        for k, rs in per.items():
            ok = [r for r in rs if r["answer"] is not None]
            entry = {
                "blowups": len(rs) - len(ok),
                "pops": round(sum(r["pops"] for r in ok) / len(ok), 1) if ok else None,
                "peak": round(sum(r["peak"] for r in ok) / len(ok), 1) if ok else None,
            }
            if ok and "rounds" in ok[0]:
                entry["rounds"] = round(sum(r["rounds"] for r in ok) / len(ok), 2)
            avg[k] = entry
        out[n] = {"seeds_used": used, "seeds_skipped_unreachable": skipped,
                  "avg_answer": round(sum(per["bfs_full"][i]["answer"] for i in range(len(used))) / len(used), 2),
                  "avg": avg}
    return out


# --------------------------------------------------------------------------
# 印表
# --------------------------------------------------------------------------

def fmt(r):
    if r is None:
        return f"{'不適用':>22}"
    a = "爆掉" if r["answer"] is None else str(r["answer"])
    extra = f" ×{r['rounds']}輪" if "rounds" in r else ""
    return f"{a:>5} {r['pops']:>9,} {r['peak']:>8,}{extra}"


def print_block(title, table):
    print(f"\n=== {title} ===（每格：答案  pops  peak）")
    names = list(table)
    print(f"{'做法':<40}" + "".join(f"{nm:>28}" for nm in names))
    for k, (label, _) in METHODS.items():
        print(f"{label:<40}" + "".join(f"{fmt(table[nm]['rows'][k]):>28}" for nm in names))


def run() -> dict:
    res = {"cap": CAP, "methods": {k: v[0] for k, v in METHODS.items()}}
    res["main_n100"] = main_table(100)
    res["unreachable_n100"] = unreachable_table(100)
    res["random_avg"] = random_averages()
    return res


def main() -> None:
    out = out_dir_from_args(__doc__.splitlines()[0])
    t0 = time.perf_counter()
    res = run()
    print_block("n = 100", res["main_n100"])
    print_block("n = 100，走不到終點", res["unreachable_n100"])
    for n, v in res["random_avg"].items():
        print(f"\n=== 隨機 30% 是牆，n = {n}，{len(v['seeds_used'])} 個走得到的 seed"
              f"（跳過走不到的 seed：{v['seeds_skipped_unreachable']}），平均答案 {v['avg_answer']} ===")
        for k, (label, _) in METHODS.items():
            a = v["avg"][k]
            rd = f"  平均 {a['rounds']} 輪" if "rounds" in a else ""
            bl = f"  爆掉 {a['blowups']} 次" if a["blowups"] else ""
            if a["pops"] is None:
                print(f"{label:<40} 全部 {a['blowups']} 個方格都爆掉（超過 {CAP:,} 次取出）")
            else:
                print(f"{label:<40} pops {a['pops']:>10,}  peak {a['peak']:>9,}{rd}{bl}")
    path = write_json(out / "heuristic_keep3.json", res, indent=2)
    print("\n寫入：", path, f"（{time.perf_counter() - t0:.1f} 秒）")


if __name__ == "__main__":
    main()
