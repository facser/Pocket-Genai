"""《d20 法典》版面底圖產生器：程式畫幾何，AI 畫人物。

每件作品產生兩張圖（放進 ComfyUI/input/）：
  plate_XX.png    圖生圖的起始底圖：羊皮紙外框、傾斜戰棋地圖、二十面骰光環、
                  浮卡、寶石骰色票、封蠟，以及引導角色位置的淡色剪影
  control_XX.png  ControlNet（canny）控制圖：只有幾何線條，鎖住版面骨架

用法：python make_plates.py [輸出資料夾]（預設為本檔旁的 input/）
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PARCHMENT = (239, 230, 210)
INK_NAVY = (20, 27, 45)
GRID = (44, 56, 84)
HALO = (243, 227, 181)
SEAL = (122, 22, 34)

PALETTES = {
    "01": ["#1E2A5A", "#E8B64C", "#F4EBD8", "#11131C", "#7FD4D9"],  # Pocket DM
    "02": ["#9F1239", "#8A94A6", "#F59E0B", "#120D0A", "#EDE6D6"],  # 艾登
    "03": ["#1A1625", "#6B6570", "#C1121F", "#B08D57", "#E6ECF2"],  # 瓦爾德
}
GLOW = {"01": (255, 214, 120), "02": (255, 196, 80), "03": (235, 60, 70)}

# 每件作品的版面（座標皆為畫面寬高的比例）
LAYOUTS = {
    # 21:9 寬銀幕海報
    "poster": dict(
        size=(1536, 640), panel=(0.50, 0.52, 0.86, 0.80, -5), halo=(0.64, 0.40, 0.36),
        node=(0.31, 0.47), head=(0.64, 0.32, 0.075), body=(0.555, 0.73, 0.20, 1.04),
        arm=((0.58, 0.50), (0.33, 0.47)), dice=(0.05, 0.10, 0.026, "h"),
        circle_card=(0.87, 0.27, 0.13), table_card=(0.80, 0.56, 0.94, 0.86),
        sketch_card=(0.76, 0.63, 0.83, 0.82), seal=(0.962, 0.915, 0.035), band=None,
    ),
    # 4:5 學習圖卡：上 60% 是畫面，下 40% 留白放說明
    "card": dict(
        size=(896, 1120), panel=(0.50, 0.31, 0.90, 0.50, -4), halo=(0.60, 0.22, 0.20),
        node=(0.26, 0.32), head=(0.60, 0.18, 0.050), body=(0.44, 0.76, 0.26, 0.62),
        arm=((0.53, 0.32), (0.28, 0.32)), dice=(0.06, 0.035, 0.030, "h"),
        circle_card=(0.86, 0.13, 0.075), table_card=None, sketch_card=None,
        seal=(0.93, 0.955, 0.025), band=None,
    ),
    # 2:3 書籍封面：上 15% 留白放書名，角色佔下方四分之三，色票移到底部
    "cover": dict(
        size=(832, 1248), panel=(0.50, 0.58, 0.88, 0.70, -5), halo=(0.56, 0.36, 0.24),
        node=(0.24, 0.52), head=(0.56, 0.33, 0.048), body=(0.40, 0.78, 0.30, 1.0),
        arm=((0.48, 0.48), (0.26, 0.52)), dice=(0.30, 0.955, 0.035, "h"),
        circle_card=None, table_card=None, sketch_card=(0.78, 0.62, 0.94, 0.78),
        seal=(0.93, 0.965, 0.025), band=0.15,
    ),
}

WORKS = [("01", "poster", "01"), ("02", "poster", "02"), ("03", "poster", "03"),
         ("04", "card", "02"), ("05", "cover", "01")]


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def rotated_rect(cx, cy, w, h, deg):
    a = math.radians(deg)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)))
    return pts


def icosahedron_edges(cx, cy, r, rx=0.55, ry=0.35):
    phi = (1 + 5 ** 0.5) / 2
    v = []
    for a in (-1, 1):
        for b in (-phi, phi):
            v += [(0, a, b), (a, b, 0), (b, 0, a)]
    v = np.array(v, dtype=float)
    v /= np.linalg.norm(v[0])
    rot_x = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    rot_y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    p = v @ rot_x.T @ rot_y.T
    edges = []
    for i in range(12):
        for j in range(i + 1, 12):
            if abs(np.linalg.norm(v[i] - v[j]) - 2 / np.linalg.norm([0, 1, phi])) < 1e-6:
                edges.append(((cx + r * p[i, 0], cy + r * p[i, 1]), (cx + r * p[j, 0], cy + r * p[j, 1])))
    return edges


def grid_lines(poly, step):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    lines = []
    x = min(xs)
    while x < max(xs):
        lines.append(((x, min(ys)), (x, max(ys))))
        x += step
    y = min(ys)
    while y < max(ys):
        lines.append(((min(xs), y), (max(xs), y)))
        y += step
    return lines


def make(work_id, layout_key, palette_key, out_dir):
    L = LAYOUTS[layout_key]
    W, H = L["size"]
    rng = np.random.default_rng(int(work_id))

    # ---------- 底圖 ----------
    noise = rng.normal(0, 6, (H, W, 1))
    base = np.clip(np.array(PARCHMENT, float) + noise, 0, 255).astype(np.uint8)
    plate = Image.fromarray(base, "RGB")
    d = ImageDraw.Draw(plate, "RGBA")

    cx, cy, pw, ph, deg = L["panel"]
    panel = rotated_rect(cx * W, cy * H, pw * W, ph * H, deg)
    panel_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(panel_mask).polygon(panel, fill=255)
    panel_mask = panel_mask.filter(ImageFilter.GaussianBlur(3))
    panel_img = Image.new("RGB", (W, H), INK_NAVY)
    gd = ImageDraw.Draw(panel_img)
    for a, b in grid_lines(panel, W / 40):
        gd.line([a, b], fill=GRID, width=1)
    plate.paste(panel_img, (0, 0), panel_mask)

    hx, hy, hr = L["halo"]
    halo_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo_layer)
    hd.ellipse([hx * W - hr * H, hy * H - hr * H, hx * W + hr * H, hy * H + hr * H], outline=HALO + (200,), width=2)
    for a, b in icosahedron_edges(hx * W, hy * H, hr * H * 0.92):
        hd.line([a, b], fill=HALO + (170,), width=2)
    for k in range(20):
        t = 2 * math.pi * k / 20
        r1, r2 = hr * H, hr * H * 1.06
        hd.line([(hx * W + r1 * math.cos(t), hy * H + r1 * math.sin(t)),
                 (hx * W + r2 * math.cos(t), hy * H + r2 * math.sin(t))], fill=HALO + (220,), width=2)
    plate = Image.alpha_composite(plate.convert("RGBA"), halo_layer.filter(ImageFilter.GaussianBlur(0.6)))

    # 發光節點
    nx, ny = L["node"]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gl = ImageDraw.Draw(glow)
    for i, rr in enumerate(np.linspace(0.10, 0.01, 14)):
        gl.ellipse([nx * W - rr * H, ny * H - rr * H, nx * W + rr * H, ny * H + rr * H],
                   fill=GLOW[palette_key] + (int(10 + i * 10),))
    plate = Image.alpha_composite(plate, glow.filter(ImageFilter.GaussianBlur(6)))

    # 角色剪影（只用來引導位置，AI 會重畫）
    sil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sil)
    sx, sy, sr = L["head"]
    # v2：剪影改淡、改模糊、拿掉手臂，避免 AI 把剪影的形狀和顏色照抄成衣服
    sd.ellipse([sx * W - sr * H, sy * H - sr * H, sx * W + sr * H, sy * H + sr * H], fill=(228, 218, 206, 150))
    bx1, by_top, bw, by_bot = L["body"]
    sd.polygon([(sx * W - 0.06 * W, (sy + sr) * H), (sx * W + 0.06 * W, (sy + sr) * H),
                (bx1 * W + bw * W, by_bot * H), (bx1 * W, by_bot * H)], fill=(214, 204, 196, 120))
    (ax, ay), (tx, ty) = L["arm"]
    plate = Image.alpha_composite(plate, sil.filter(ImageFilter.GaussianBlur(16)))

    d = ImageDraw.Draw(plate)
    if L["circle_card"]:
        ccx, ccy, cr = L["circle_card"]
        d.ellipse([ccx * W - cr * H, ccy * H - cr * H, ccx * W + cr * H, ccy * H + cr * H], fill=(16, 20, 34), outline=HALO, width=2)
        for f in (0.75, 0.5, 0.25):
            d.ellipse([ccx * W - cr * H * f, ccy * H - cr * H * f, ccx * W + cr * H * f, ccy * H + cr * H * f], outline=(120, 110, 90), width=1)
    for key, fill in (("table_card", (230, 218, 192)), ("sketch_card", (244, 238, 224))):
        if L[key]:
            x1, y1, x2, y2 = L[key]
            d.rectangle([x1 * W, y1 * H, x2 * W, y2 * H], fill=fill, outline=(150, 130, 100), width=2)
    dx0, dy0, dstep, _ = L["dice"]
    for i, c in enumerate(PALETTES[palette_key]):
        r = dstep * W * 0.38
        x = (dx0 + i * dstep) * W
        hexagon = [(x + r * math.cos(math.pi / 6 + k * math.pi / 3), dy0 * H + r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
        d.polygon(hexagon, fill=hex_rgb(c), outline=(60, 50, 40))
    scx, scy, sr2 = L["seal"]
    d.ellipse([scx * W - sr2 * H, scy * H - sr2 * H, scx * W + sr2 * H, scy * H + sr2 * H], fill=SEAL)
    if L["band"]:
        d.rectangle([0, 0, W, L["band"] * H], fill=PARCHMENT)

    plate.convert("RGB").save(out_dir / f"plate_{work_id}.png")

    # ---------- 控制圖（canny 風格：黑底白線） ----------
    ctl = Image.new("L", (W, H), 0)
    c = ImageDraw.Draw(ctl)
    c.polygon(panel, outline=255, width=2)
    m = 0.03 * min(W, H)
    c.rectangle([m, m, W - m, H - m], outline=255, width=2)
    # v2：控制圖不再畫方格，避免方格被畫成搶戲的粗金線
    ctl_grid_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ctl_grid_mask).polygon(panel, fill=255)
    ctl = Image.composite(ctl, Image.new("L", (W, H), 0), ctl_grid_mask)
    c = ImageDraw.Draw(ctl)
    c.polygon(panel, outline=255, width=2)
    c.rectangle([m, m, W - m, H - m], outline=255, width=2)
    c.ellipse([hx * W - hr * H, hy * H - hr * H, hx * W + hr * H, hy * H + hr * H], outline=255, width=2)
    for a, b in icosahedron_edges(hx * W, hy * H, hr * H * 0.92):
        c.line([a, b], fill=255, width=2)
    if L["circle_card"]:
        c.ellipse([ccx * W - cr * H, ccy * H - cr * H, ccx * W + cr * H, ccy * H + cr * H], outline=255, width=2)
    for key in ("table_card", "sketch_card"):
        if L[key]:
            x1, y1, x2, y2 = L[key]
            c.rectangle([x1 * W, y1 * H, x2 * W, y2 * H], outline=255, width=2)
    # 角色區域留黑：控制圖只鎖版面，不在人物身上畫線
    c.ellipse([sx * W - sr * H * 1.3, sy * H - sr * H * 1.3, sx * W + sr * H * 1.3, sy * H + sr * H * 1.3], fill=0)
    c.polygon([(sx * W - 0.08 * W, (sy + sr) * H), (sx * W + 0.08 * W, (sy + sr) * H),
               (bx1 * W + bw * W + 0.02 * W, by_bot * H), (bx1 * W - 0.02 * W, by_bot * H)], fill=0)
    c.line([(ax * W, ay * H), (tx * W, ty * H)], fill=0, width=max(20, int(0.06 * H)))
    # 浮卡在角色前面，黑底之後再畫一次
    if L["circle_card"]:
        c.ellipse([ccx * W - cr * H, ccy * H - cr * H, ccx * W + cr * H, ccy * H + cr * H], outline=255, width=2)
    for key in ("table_card", "sketch_card"):
        if L[key]:
            x1, y1, x2, y2 = L[key]
            c.rectangle([x1 * W, y1 * H, x2 * W, y2 * H], fill=0, outline=255, width=2)
    if L["band"]:
        c.rectangle([0, 0, W, L["band"] * H], fill=0)
    ctl.convert("RGB").save(out_dir / f"control_{work_id}.png")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "input"
    out.mkdir(parents=True, exist_ok=True)
    for wid, lk, pk in WORKS:
        make(wid, lk, pk, out)
        print("ok", wid, LAYOUTS[lk]["size"])
