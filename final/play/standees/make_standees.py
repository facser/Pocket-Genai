"""把角色全身圖做成遊戲裡的「剪紙立牌」貼圖（沒有畫框，沿著人物輪廓切下）。

用法（在 repo 根目錄）：
    python final/play/standees/make_standees.py

三種來源、三種去背方法：
    綠幕全身圖（Nano Banana 產生）  standees/src/*.jpeg   → 色鍵去背＋去綠邊
    寫實全身畫（第二批角色）        cast/img/*.webp       → OpenCV GrabCut（給定人物大概位置）
    木刻版畫（第二批怪物圖鑑）      cast/img/*.webp       → 墨色門檻＋形態學閉合，連同羊皮紙底一起切成貼紙形

每張圖都會：裁到人物範圍 → 外圍加一圈深褐色切邊（紙卡的切口）→ 存成透明 webp。

輸出：
    final/play/standees/<key>.webp   每張立牌的貼圖（方便檢查）
    final/play/standees.js           以 base64 內嵌的同一批貼圖；
                                     用 <script> 載入，所以 file:// 開啟也能當 WebGL 貼圖
"""
import base64
import io
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAST = ROOT / "cast" / "img"
SRC = HERE / "src"
OUT_JS = HERE.parent / "standees.js"

MAX_H = 1024            # 貼圖高度上限
EDGE = 5                # 深色切邊寬（像素，以 1024 高為準）
EDGE_RGB = (46, 29, 16)

# key: (方法, 來源檔, 參數)
CARDS = {
    "halia":   ("green", SRC / "哈莉亞正面.jpeg", {}),
    "garaele": ("green", SRC / "嘉蕾兒修女正面.jpeg", {}),
    # GrabCut 參數：外框（可能是背景）、內框（可能是人物）、確定是人物的幾塊，皆為 (y0, y1, x0, x1) 比例
    "sildar":  ("grabcut", CAST / "sildar.webp", {
        "outer": (.02, .98, .18, .82), "inner": (.06, .97, .33, .67), "sure": [(.12, .6, .42, .58)]}),
    "toblen":  ("grabcut", CAST / "toblen.webp", {
        "outer": (.02, .99, .24, .80), "inner": (.05, .97, .34, .70),
        "sure": [(.08, .2, .47, .56), (.25, .7, .42, .6), (.75, .93, .5, .6), (.85, .95, .38, .45)]}),
    "klarg":   ("woodcut", CAST / "klarg.webp", {}),
    "ripper":  ("woodcut", CAST / "ripper.webp", {}),
}


def read_bgr(path):
    return cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)


def largest_filled(mask):
    """只留最大的一塊，並把裡面的洞補起來。"""
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    if n <= 1:
        return mask.astype(np.uint8)
    m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    ff = m.copy()
    cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return m | (1 - ff)


def cut_green(bgr):
    im = bgr.astype(np.int16)
    b, g, r = im[..., 0], im[..., 1], im[..., 2]
    d = g - np.maximum(r, b)
    alpha = np.clip((90 - d) / 50.0, 0, 1).astype(np.float32)
    solid = largest_filled(alpha > 0.5)
    alpha = alpha * cv2.dilate(solid, np.ones((5, 5), np.uint8))
    # 去綠邊：邊緣附近的綠色壓回紅藍的平均
    near = cv2.dilate((alpha < 0.99).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    fix = bgr.copy()
    lim = ((im[..., 0] + im[..., 2]) // 2 + 8).clip(0, 255).astype(np.uint8)
    fix[..., 1] = np.where(near, np.minimum(bgr[..., 1], lim), bgr[..., 1])
    return fix, alpha


def cut_grabcut(bgr, p):
    s = 0.4                                   # 縮小再算，比較快
    small = cv2.resize(bgr, None, fx=s, fy=s)
    h, w = small.shape[:2]
    m = np.full((h, w), cv2.GC_BGD, np.uint8)

    def box(v, lab):
        y0, y1, x0, x1 = v
        m[int(h * y0):int(h * y1), int(w * x0):int(w * x1)] = lab
    box(p["outer"], cv2.GC_PR_BGD)
    box(p["inner"], cv2.GC_PR_FGD)
    for v in p["sure"]:
        box(v, cv2.GC_FGD)
    cv2.grabCut(small, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 10, cv2.GC_INIT_WITH_MASK)
    a = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = largest_filled(a)
    a = cv2.resize(a.astype(np.float32), (bgr.shape[1], bgr.shape[0]), interpolation=cv2.INTER_LINEAR)
    a = cv2.GaussianBlur(a, (5, 5), 0)
    return bgr, np.clip((a - 0.5) * 3 + 0.5, 0, 1)


def cut_woodcut(bgr):
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    ink = (gray < 110).astype(np.uint8)
    k = max(9, int(min(gray.shape) * 0.03) | 1)
    m = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m = largest_filled(m)
    # 留一點羊皮紙邊，像沿著版畫剪下來的貼紙
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k // 2 | 1, k // 2 | 1)))
    a = cv2.GaussianBlur(m.astype(np.float32), (5, 5), 0)
    return bgr, np.clip((a - 0.5) * 3 + 0.5, 0, 1)


def finish(bgr, alpha):
    """裁到人物範圍、縮到 MAX_H、外圍加深色切邊，回傳 RGBA 的 PIL 圖。"""
    ys, xs = np.where(alpha > 0.5)
    pad = int(max(alpha.shape) * 0.012) + 2
    y0, y1 = max(0, ys.min() - pad), min(alpha.shape[0], ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(alpha.shape[1], xs.max() + pad)
    bgr, alpha = bgr[y0:y1, x0:x1], alpha[y0:y1, x0:x1]
    k = min(1.0, MAX_H / bgr.shape[0])
    if k < 1:
        size = (round(bgr.shape[1] * k), round(bgr.shape[0] * k))
        bgr = cv2.resize(bgr, size, interpolation=cv2.INTER_AREA)
        alpha = cv2.resize(alpha, size, interpolation=cv2.INTER_AREA)
    # 四周留空間給切邊
    e = EDGE + 2
    bgr = cv2.copyMakeBorder(bgr, e, e, e, e, cv2.BORDER_CONSTANT, value=0)
    alpha = cv2.copyMakeBorder(alpha, e, e, e, e, cv2.BORDER_CONSTANT, value=0)
    edge = cv2.dilate((alpha > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (EDGE * 2 + 1,) * 2))
    edge = cv2.GaussianBlur(edge.astype(np.float32), (3, 3), 0)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    a = alpha[..., None]
    out_rgb = rgb * a + np.array(EDGE_RGB, np.float32) * (1 - a)
    out_a = np.maximum(alpha, edge)
    img = np.dstack([out_rgb, out_a * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


def main():
    data, sizes = {}, {}
    for key, (method, src, p) in CARDS.items():
        bgr = read_bgr(src)
        if method == "green":
            bgr, a = cut_green(bgr)
        elif method == "grabcut":
            bgr, a = cut_grabcut(bgr, p)
        else:
            bgr, a = cut_woodcut(bgr)
        img = finish(bgr, a)
        img.save(HERE / f"{key}.webp", "WEBP", quality=84, method=6)
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=80, method=6)
        data[key] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
        sizes[key] = list(img.size)
        print(f"{key:8s} {method:8s} {img.size}  {len(buf.getvalue()) // 1024} KB")
    OUT_JS.write_text(
        "// 由 final/play/standees/make_standees.py 產生：角色剪紙立牌貼圖（透明 webp，base64）\n"
        "window.PDM_STANDEES = " + json.dumps(data) + ";\n"
        "window.PDM_STANDEE_SIZE = " + json.dumps(sizes) + ";\n", encoding="utf-8")
    print("wrote", OUT_JS)


if __name__ == "__main__":
    main()
