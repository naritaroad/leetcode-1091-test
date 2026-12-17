"""實驗共用的路徑設定與 JSON 輸出。

每支實驗程式都從 repo 根目錄執行，例如 `python -X utf8 experiments/complexity_counts.py`；
import 這個模組時會把 src/ 加進 sys.path，之後就能 `import solution`、`import layered`。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DATA = ROOT / "data"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def out_dir_from_args(description: str) -> Path:
    """解析 `--out 資料夾`（預設 data/），回傳輸出資料夾。"""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--out", type=Path, default=DATA, help="輸出資料夾（預設 data/）")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    return args.out


def write_json(path: Path, obj, indent: int = 1) -> Path:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=indent), encoding="utf-8")
    return path
