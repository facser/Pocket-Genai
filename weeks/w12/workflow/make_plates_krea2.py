"""Krea 2 用的版面底圖：版面與 make_plates.py 相同，只把尺寸放大到 Krea 2 的原生解析度（約 2.7 MP，邊長為 16 的倍數）。

輸出 k2_plate_XX.png（控制圖 Krea 2 用不到，不輸出）。
用法：python make_plates_krea2.py [輸出資料夾]
"""
import shutil
import sys
import tempfile
from pathlib import Path

import make_plates as mp

SIZES = {"poster": (2560, 1072), "card": (1600, 2000), "cover": (1440, 2160)}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "input"
    out.mkdir(parents=True, exist_ok=True)
    for key, size in SIZES.items():
        mp.LAYOUTS[key]["size"] = size
    with tempfile.TemporaryDirectory() as tmp:
        for wid, lk, pk in mp.WORKS:
            mp.make(wid, lk, pk, Path(tmp))
            shutil.copyfile(Path(tmp) / f"plate_{wid}.png", out / f"k2_plate_{wid}.png")
            print("ok", wid, SIZES[lk])
