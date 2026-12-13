"""B 組底圖（圖生圖的起點，只決定明暗與紙色，不決定內容）。
  b_plate_portrait.png 1440×1920（3:4）：深暖色背景，人形位置（頭在上方約 1/10，身體到底部）較亮，引導全身站姿
  b_plate_paper.png    1600×2000（4:5）：舊米白紙，纖維與輕微斑點，中央略亮
用法：python make_plates_b.py [輸出資料夾]   （只需要 numpy、Pillow，ComfyUI 環境都有）
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

rng = np.random.default_rng(20261211)


def noise(h, w, blur):
    n = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    n = np.asarray(n, np.float32)
    return (n - n.mean()) / (n.std() + 1e-6)


def portrait(w=1440, h=1920):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    head = np.exp(-(((x - w / 2) / (0.12 * w)) ** 2 + ((y - 0.11 * h) / (0.07 * h)) ** 2))
    body = np.exp(-(((x - w / 2) / (0.26 * w)) ** 2 + ((y - 0.55 * h) / (0.42 * h)) ** 2))
    light = np.clip(0.55 * head + 0.35 * body, 0, 1)[..., None]
    dark, warm = np.array([26, 20, 17], np.float32), np.array([120, 92, 70], np.float32)
    img = dark + (warm - dark) * light + 4 * noise(h, w, 18)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def paper(w=1600, h=2000):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w / 2) / w) ** 2 + ((y - h / 2) / h) ** 2)
    base = np.array([232, 222, 200], np.float32) - 40 * np.clip(r - 0.3, 0, 1)[..., None]
    fiber = 5 * noise(h, w, 1.2) + 2.5 * noise(h, w, 30)
    img = base + fiber[..., None] * np.array([1, 1, 1.2], np.float32)
    spots = np.clip(noise(h, w, 6) - 2.6, 0, None)  # 稀疏的黃褐斑
    img -= spots[..., None] * np.array([10, 18, 30], np.float32)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "input"
    out.mkdir(parents=True, exist_ok=True)
    portrait().save(out / "b_plate_portrait.png")
    paper().save(out / "b_plate_paper.png")
    print("ok", out / "b_plate_portrait.png", out / "b_plate_paper.png")
