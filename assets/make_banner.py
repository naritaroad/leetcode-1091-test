"""產生 README 橫幅 assets/banner.svg。

右邊方格上的水波與路徑是 src/solution.py 的 bfs_trace 真正跑出來的結果：
格子的顏色代表 BFS 的距離（第幾層），金色線是找到的最短路徑。
水波會依距離一層一層亮起、到終點後畫出路徑，然後循環。

執行（在 repo 根目錄）：python -X utf8 assets/make_banner.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from solution import bfs_trace  # noqa: E402

W, H = 1280, 360
N = 13                     # 方格邊長
CELL = 22                  # 每格寬度（含間隔）
GAP = 3
GX, GY = 912, (H - N * CELL) // 2   # 方格左上角

STEP = 0.16                # 每一層水波相隔幾秒
CYCLE = 7.0                # 整段動畫幾秒循環一次


def make_grid() -> list[list[int]]:
    g = [[0] * N for _ in range(N)]
    walls = (
        [(r, 3) for r in range(0, 8)]                 # 左邊一道直牆，下面留口
        + [(4, c) for c in range(6, 13)]              # 中間一道橫牆，左邊留口
        + [(r, 8) for r in range(7, 12)]              # 右下一道直牆
        + [(9, c) for c in range(1, 6)]               # 左下一道橫牆
        + [(1, 6), (1, 7), (2, 10), (6, 5), (11, 11), (7, 11)]
    )
    for r, c in walls:
        g[r][c] = 1
    return g


def lerp(a: str, b: str, t: float) -> str:
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def wave_color(d: int, dmax: int) -> str:
    t = (d - 1) / max(1, dmax - 1)
    stops = ["#a5f3fc", "#22d3ee", "#3b82f6", "#6366f1", "#9333ea"]   # 近 → 遠
    k = min(int(t * (len(stops) - 1)), len(stops) - 2)
    return lerp(stops[k], stops[k + 1], t * (len(stops) - 1) - k)


def main() -> None:
    grid = make_grid()
    res = bfs_trace(grid)
    assert res.length > 0, "橫幅的方格要走得到終點"
    dmax = max(res.dist.values())
    goal_t = res.length * STEP                     # 水波到終點的時間
    pct = lambda s: f"{100 * s / CYCLE:.2f}%"      # noqa: E731

    cells = []
    for r in range(N):
        for c in range(N):
            x, y = GX + c * CELL, GY + r * CELL
            size = CELL - GAP
            if grid[r][c]:
                cells.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="4" class="wall"/>')
                continue
            cells.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="4" class="empty"/>')
            d = res.dist.get((r, c))
            if d is not None:
                cells.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="4" class="w" '
                             f'fill="{wave_color(d, dmax)}" style="animation-delay:{(d - 1) * STEP:.2f}s"/>')

    half = (CELL - GAP) / 2
    pts = " ".join(f"{GX + c * CELL + half:.1f},{GY + r * CELL + half:.1f}" for r, c in res.path)
    seg = sum(((r2 - r1) ** 2 + (c2 - c1) ** 2) ** 0.5
              for (r1, c1), (r2, c2) in zip(res.path, res.path[1:])) * CELL
    plen = round(seg) + 2
    sx, sy = GX + half, GY + half
    ex, ey = GX + (N - 1) * CELL + half, GY + (N - 1) * CELL + half

    chips = [("BFS", "O(n²)"), ("A*", "Chebyshev"), ("55", "tests"), ("7", "experiments"), ("MIT", "license")]
    chip_svg, cx = [], 72
    for strong, weak in chips:
        w = 22 + 9.6 * len(strong) + 8.2 * len(weak) + 8
        chip_svg.append(
            f'<g transform="translate({cx:.0f},268)"><rect width="{w:.0f}" height="34" rx="17" class="chip"/>'
            f'<text x="14" y="22.5" class="chipb">{strong}</text>'
            f'<text x="{20 + 9.6 * len(strong):.0f}" y="22.5" class="chipw">{weak}</text></g>')
        cx += w + 12

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">LeetCode 1091 · Shortest Path in Binary Matrix</title>
<desc id="d">BFS 在 {N}×{N} 方格上一層一層往外擴散，金色線是找到的最短路徑（{res.length} 格）。</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0b1120"/><stop offset="0.55" stop-color="#111a3a"/><stop offset="1" stop-color="#1e1550"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.78" cy="0.5" r="0.45">
    <stop offset="0" stop-color="#6366f1" stop-opacity="0.28"/><stop offset="1" stop-color="#6366f1" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1.5" cy="1.5" r="1.2" fill="#94a3b8" fill-opacity="0.13"/>
  </pattern>
  <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="0.62" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="fadeMask"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <linearGradient id="accent" x1="0" x2="1"><stop offset="0" stop-color="#67e8f9"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
</defs>
<style>
  .en {{ font-family: 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif; }}
  .zh {{ font-family: 'Noto Sans TC', 'Microsoft JhengHei', 'PingFang TC', 'Heiti TC', sans-serif; }}
  .mono {{ font-family: 'Cascadia Code', Consolas, 'SFMono-Regular', Menlo, monospace; }}
  .empty {{ fill: #1b2540; }}
  .wall {{ fill: #0a0f1d; stroke: #334155; stroke-width: 1; }}
  .w {{ animation: wave {CYCLE}s linear infinite both; }}
  .path {{ stroke-dasharray: {plen}; animation: draw {CYCLE}s ease-out infinite both; animation-delay: {goal_t:.2f}s; }}
  .chip {{ fill: #1e293b; stroke: #475569; stroke-opacity: 0.6; }}
  .chipb {{ font: 700 15px 'Segoe UI', Helvetica, Arial, sans-serif; fill: #e2e8f0; }}
  .chipw {{ font: 400 15px 'Segoe UI', Helvetica, Arial, sans-serif; fill: #94a3b8; }}
  @keyframes wave {{ 0% {{ opacity: 0; transform: scale(1); }} 3% {{ opacity: 1; }} 78% {{ opacity: 1; }} 92%, 100% {{ opacity: 0; }} }}
  @keyframes draw {{ 0% {{ stroke-dashoffset: {plen}; opacity: 1; }} {pct(1.2)} {{ stroke-dashoffset: 0; opacity: 1; }}
                    {pct(CYCLE - goal_t - 0.9)} {{ stroke-dashoffset: 0; opacity: 1; }} {pct(CYCLE - goal_t - 0.5)}, 100% {{ stroke-dashoffset: 0; opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .w, .path {{ animation: none; }} }}
</style>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#fadeMask)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<rect x="0" y="0" width="{W}" height="4" fill="url(#accent)"/>

<g>
  <text x="72" y="92" class="mono" font-size="17" fill="#67e8f9" letter-spacing="1.5">LEETCODE 1091 · MEDIUM · GRAPH / BFS</text>
  <text x="70" y="156" class="en" font-size="54" font-weight="700" fill="#f8fafc">Shortest Path in</text>
  <text x="70" y="214" class="en" font-size="54" font-weight="700" fill="url(#accent)">Binary Matrix</text>
  <text x="72" y="250" class="zh" font-size="20" fill="#cbd5e1">二進制矩陣中的最短路徑　BFS／A* 解法、測試與可重現的實驗數據</text>
  {"".join(chip_svg)}
</g>

<g>
  {"".join(cells)}
  <polyline points="{pts}" fill="none" stroke="#0b1120" stroke-opacity="0.55" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" class="path"/>
  <polyline points="{pts}" fill="none" stroke="#fbbf24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" class="path"/>
  <circle cx="{sx}" cy="{sy}" r="6" fill="#f8fafc" stroke="#0b1120" stroke-width="2"/>
  <circle cx="{ex}" cy="{ey}" r="6" fill="#fbbf24" stroke="#0b1120" stroke-width="2"/>
  <text x="{GX - 10}" y="{GY + 15}" class="mono" font-size="12" fill="#94a3b8" text-anchor="end">(0,0)</text>
  <text x="{GX + N * CELL + 6}" y="{GY + N * CELL - 7}" class="mono" font-size="12" fill="#94a3b8">(n-1,n-1)</text>
  <text x="{GX + N * CELL / 2}" y="{GY + N * CELL + 22}" class="mono" font-size="12" fill="#64748b" text-anchor="middle">bfs_trace · length {res.length} · expanded {res.expanded_count}</text>
</g>
</svg>
'''
    out = ROOT / "assets" / "banner.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"寫入 {out}：長度 {res.length}，展開 {res.expanded_count} 格，最遠距離 {dmax}")


if __name__ == "__main__":
    main()
