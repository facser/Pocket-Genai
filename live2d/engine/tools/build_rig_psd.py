"""See-Through 拆層 PSD → Anime2.5DRig 用的綁定 PSD。

做四件事：
1. 合併兩次拆層（可選）：A＝頭到腰的近景（臉、眼、嘴、前髮解析度高），
   B＝包含雙手的寬景（手臂、衣服、後髮完整，不會斷手）。臉部圖層取 A，其餘取 B。
2. 隱藏 See-Through 憑空補畫的圖層（--hide，例如阿嘉莎蓋在左眼上的 ears-r）。
3. 去掉左右後綴 -l / -r（Anime2.5DRig 依臉的中線自己分左右）。
4. 依兩眼連線的傾斜角，畫專屬的閉眼圖層 eye_close：
   眼睛範圍先用周圍膚色補平，再沿眼線畫一條外眼角較粗的閉眼弧線。

用法（裁切值是原圖上的 x,y,寬,高，和 ComfyUI 裁切節點填的一樣）：
  python build_rig_psd.py --a 阿嘉莎.psd --a-crop 900,0,1920,1603 ^
      --b 阿嘉莎_wide.psd --b-crop 600,0,2720,1603 --hide ears-r --out 阿嘉莎_rig.psd
沒有寬景時省略 --b / --b-crop。另外會輸出 <out>.json，記錄放回海報用的位置與比例。
需要 psd-tools、numpy、scipy、Pillow。
"""
import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from scipy import ndimage

HEAD = {"face", "facedetail", "nose", "mouth", "eyewhite", "irides", "eyelash", "eyebrow",
        "ears", "earwear", "headwear", "eyewear", "front hair"}
EYE = ("eyewhite", "irides", "eyelash")


def base(name):
    return re.sub(r"-(l|r)$", "", name)


# 輸出時的圖層名稱。See-Through 的 mouth 是畫好的嘴（不論張開或閉著），Anime2.5DRig 會把 mouth 當成「張嘴」，
# 平常改顯示它自己的汎用閉嘴，表情就被換掉了。改名成 mouth_close＝靜止時的嘴，照原圖顯示、不自動補嘴。
OUT_NAME = {"mouth": "mouth_close"}


def out_name(name):
    b = base(name)
    return OUT_NAME.get(b, b)


def load(path, crop, hide):
    """讀 See-Through PSD，把每層的位置換算回原圖座標。"""
    psd = PSDImage.open(path)
    x, y, w, h = crop
    side = max(w, h)                      # See-Through 先置中補成正方形再縮放
    s = psd.width / side                  # 畫布像素 / 原圖像素
    padx, pady = (side - w) / 2, (side - h) / 2
    out = []
    for l in psd.descendants():
        if l.is_group() or l.name in hide or not l.visible:
            continue
        im = l.topil()
        if im is None or im.width * im.height < 64:     # See-Through 偶爾輸出只有 1～3 px 的空圖層
            continue
        out.append(dict(name=l.name, im=im.convert("RGBA"),
                        sx=l.left / s - padx + x, sy=l.top / s - pady + y, s=s))
    return out, s


def merge(a_layers, b_layers):
    """B 的圖層順序為主，B 的臉部圖層整組換成 A 的，放在 B 原本 face 的位置。"""
    if not b_layers:
        return a_layers
    head_a = [l for l in a_layers if base(l["name"]) in HEAD]
    names_b = [base(l["name"]) for l in b_layers]
    at = names_b.index("face") if "face" in names_b else next(
        (i for i, n in enumerate(names_b) if n in HEAD), len(b_layers))
    # 近景缺的臉部圖層（例如幸運女神近景沒有 eyewhite）從寬景補，放在寬景裡它後面第一個近景也有的圖層之前
    have = {base(l["name"]) for l in head_a}
    head = list(head_a)
    b_head = [l for l in b_layers if base(l["name"]) in HEAD]
    for i, l in enumerate(b_head):
        if base(l["name"]) in have:
            continue
        nxt = next((base(m["name"]) for m in b_head[i + 1:] if base(m["name"]) in have), None)
        pos = next((j for j, m in enumerate(head) if base(m["name"]) == nxt), len(head))
        head.insert(pos, l)
        print("從寬景補上", l["name"])
    # 兩次拆層都有的身體圖層，前後順序照近景排（See-Through 寬景偶爾把手臂排到後髮底下，
    # 例如阿嘉莎寬景的 handwear-l 在最底層，上臂被頭髮蓋住，手看起來和身體分開）
    order_a = [l["name"] for l in a_layers]
    slots = [i for i, l in enumerate(b_layers) if base(l["name"]) not in HEAD and l["name"] in order_a]
    picked = sorted((b_layers[i] for i in slots), key=lambda l: order_a.index(l["name"]))
    if [b_layers[i]["name"] for i in slots] != [l["name"] for l in picked]:
        print("身體圖層照近景重排：", " < ".join(l["name"] for l in picked))
    b_layers = list(b_layers)
    for i, l in zip(slots, picked):
        b_layers[i] = l
    out = []
    for i, l in enumerate(b_layers):
        if i == at:
            out.extend(head)
        if base(l["name"]) not in HEAD:
            out.append(l)
    if at >= len(b_layers):
        out.extend(head)
    return out


def fix_eye_order(layers):
    """眼白一定要在虹膜下面（See-Through 偶爾把 eyewhite 排在 irides 上面，眼睛就變成一片白）。"""
    names = [base(l["name"]) for l in layers]
    if "irides" not in names:
        return layers
    first_iris = names.index("irides")
    late = [l for i, l in enumerate(layers) if names[i] == "eyewhite" and i > first_iris]
    if late:
        print("眼白移到虹膜下面：", ", ".join(l["name"] for l in late))
        rest = [l for l in layers if l not in late]
        k = next(i for i, l in enumerate(rest) if base(l["name"]) == "irides")
        layers = rest[:k] + late + rest[k:]
    return layers


def resize_rgba(im, f):
    if abs(f - 1) < 1e-3:
        return im
    size = (max(1, round(im.width * f)), max(1, round(im.height * f)))
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def place(layers, region, so):
    """換到輸出畫布（region 範圍、每原圖像素 so 個畫布像素），超出畫布的部分裁掉。"""
    rx, ry, rw, rh = region
    W, H = round(rw * so), round(rh * so)
    out = []
    for l in layers:
        im = resize_rgba(l["im"], so / l["s"])
        x, y = round((l["sx"] - rx) * so), round((l["sy"] - ry) * so)
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + im.width), min(H, y + im.height)
        if x1 <= x0 or y1 <= y0:
            continue
        im = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
        if im.getchannel("A").getbbox() is None:
            continue
        out.append(dict(name=l["name"], im=im, x=x0, y=y0))
    return (W, H), out


def canvas_rgba(l, W, H):
    a = np.zeros((H, W, 4), np.float32)
    im = np.asarray(l["im"], np.float32) / 255
    a[l["y"]:l["y"] + im.shape[0], l["x"]:l["x"] + im.shape[1]] = im
    return a


def stroke(points, widths, size, k=4):
    """沿折線畫粗細漸變的筆畫，回傳 0–1 的 alpha（k 倍超取樣後縮回）。"""
    W, H = size
    m = Image.new("L", (W * k, H * k), 0)
    d = ImageDraw.Draw(m)
    p = np.asarray(points, np.float64)
    tang = np.gradient(p, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    half = np.asarray(widths)[:, None] / 2
    poly = np.concatenate([p + nrm * half, (p - nrm * half)[::-1]]) * k
    d.polygon([tuple(q) for q in poly], fill=255)
    for q, r in zip(p * k, half[:, 0] * k):          # 圓頭，避免鋸齒
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=255)
    return np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255


def make_eye_close(placed, size):
    """依兩眼連線的傾斜角，產生兩眼的閉眼圖層（膚色補底＋閉眼弧線）。"""
    W, H = size
    by = {}
    for l in placed:
        m = re.match(r"^(eyewhite|irides|eyelash)-(l|r)$", l["name"])
        if m:
            by.setdefault(m.group(2), {})[m.group(1)] = canvas_rgba(l, W, H)
    faces = [canvas_rgba(l, W, H) for l in placed if base(l["name"]) == "face"]
    if len(by) != 2 or not faces:
        print("找不到兩眼或臉，略過閉眼圖層")
        return None, None
    face = faces[0]
    for f in faces[1:]:
        face = f + face * (1 - f[..., 3:4])
    fa = face[..., 3]
    fy, fx = np.nonzero(fa > 0.5)
    face_cx = fx.mean()

    eyes = []
    for side, parts in by.items():
        union = np.max([p[..., 3] for p in parts.values()], axis=0)
        iris = parts.get("irides", parts[next(iter(parts))])[..., 3]
        iy, ix = np.nonzero(iris > 0.3)
        if len(ix) == 0:
            iy, ix = np.nonzero(union > 0.3)
        lash = parts.get("eyelash")
        eyes.append(dict(union=union, icx=ix.mean(), icy=iy.mean(), lash=lash))
    eyes.sort(key=lambda e: e["icx"])
    roll = math.atan2(eyes[1]["icy"] - eyes[0]["icy"], eyes[1]["icx"] - eyes[0]["icx"])
    roll = max(-0.6, min(0.6, roll))
    u = np.array([math.cos(roll), math.sin(roll)])
    v = np.array([-math.sin(roll), math.cos(roll)])       # 頭部座標的「下」

    out = np.zeros((H, W, 4), np.float32)
    info = []
    for e in eyes:
        ys, xs = np.nonzero(e["union"] > 0.25)
        c = np.array([xs.mean(), ys.mean()])
        pu = (xs - c[0]) * u[0] + (ys - c[1]) * u[1]
        pv = (xs - c[0]) * v[0] + (ys - c[1]) * v[1]
        umin, umax = np.percentile(pu, [3, 97])
        vmin, vmax = np.percentile(pv, [3, 97])
        L = umax - umin

        # 1) 膚色補底：眼睛範圍向外擴，顏色由周圍臉部膚色平滑內插
        r = max(2, round(0.06 * L))
        mask = ndimage.binary_dilation(e["union"] > 0.15, iterations=r)
        known = (fa > 0.9) & ~ndimage.binary_dilation(mask, iterations=2)
        sig = max(3.0, 0.25 * L)
        den = ndimage.gaussian_filter(known.astype(np.float32), sig)
        rgb = np.stack([ndimage.gaussian_filter(face[..., i] * known, sig) for i in range(3)], -1)
        rgb = rgb / np.maximum(den, 1e-4)[..., None]
        pa = np.clip(ndimage.gaussian_filter(mask.astype(np.float32), 1.0) * 1.15, 0, 1) * np.clip(fa * 1.2, 0, 1)
        patch = np.concatenate([rgb, pa[..., None]], -1)

        # 2) 閉眼弧線：沿眼線（傾斜角 roll），中間略往下彎，外眼角較粗並帶一小撇
        center = c + u * (umin + umax) / 2 + v * (vmin + 0.55 * (vmax - vmin))
        ends = [center - u * L / 2, center + u * L / 2]
        outer = 1 if abs(ends[1][0] - face_cx) > abs(ends[0][0] - face_cx) else -1
        th0 = float(np.clip(0.10 * L, 2.0, 6.0))
        t = np.linspace(-1, 1, 41)
        sag = 0.12 * L
        pts = [center + u * (ti * L / 2) + v * (sag * (1 - ti * ti)) for ti in t]
        wid = th0 * (0.30 + 0.70 * ((t * outer + 1) / 2) ** 1.2)
        # 外眼角的小撇：往外、略往上
        tip = center + u * (outer * L / 2)
        d = u * outer * math.cos(0.45) - v * math.sin(0.45)
        f = np.linspace(0, 1, 9)[1:]
        flick = [tip + d * (fi * 0.24 * L) for fi in f]
        if outer < 0:
            pts, wid = pts[::-1], wid[::-1]
        pts = pts + flick
        wid = np.concatenate([wid, th0 * (1 - 0.8 * f)])
        la = stroke(pts, wid, (W, H))

        if e["lash"] is not None:
            lr = e["lash"]
            sel = lr[..., 3] > 0.5
            px = lr[..., :3][sel]
            lum = px @ np.array([0.299, 0.587, 0.114])
            col = np.median(px[lum <= np.percentile(lum, 40)], axis=0) * 0.85
        else:
            col = np.array([0.25, 0.2, 0.2])
        line = np.concatenate([np.broadcast_to(col, (H, W, 3)), la[..., None]], -1)

        eye = line + patch * (1 - line[..., 3:4])            # 線在補底之上
        eye[..., :3] = np.where(eye[..., 3:4] > 1e-4,
                                (line[..., :3] * line[..., 3:4] + patch[..., :3] * patch[..., 3:4] * (1 - line[..., 3:4]))
                                / np.maximum(eye[..., 3:4], 1e-4), 0)
        out = np.where(eye[..., 3:4] >= out[..., 3:4], eye, out)    # 兩眼不重疊，取不透明度較高者
        info.append(dict(center=[round(float(center[0]), 1), round(float(center[1]), 1)], length=round(float(L), 1)))
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")
    bb = im.getchannel("A").getbbox()
    return dict(name="eye_close", im=im.crop(bb), x=bb[0], y=bb[1]), dict(roll_deg=round(math.degrees(roll), 1), eyes=info)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--a-crop", required=True)
    ap.add_argument("--b")
    ap.add_argument("--b-crop")
    ap.add_argument("--hide", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    crop = lambda s: tuple(float(v) for v in s.split(","))

    a_layers, so = load(args.a, crop(args.a_crop), set(args.hide))
    b_layers = []
    region = crop(args.a_crop)
    if args.b:
        b_layers, _ = load(args.b, crop(args.b_crop), set(args.hide))
        region = crop(args.b_crop)
    size, placed = place(fix_eye_order(merge(a_layers, b_layers)), region, so)

    eye_close, eye_info = make_eye_close(placed, size)
    if eye_close:
        last_eye = max(i for i, l in enumerate(placed) if base(l["name"]) in EYE)
        placed.insert(last_eye + 1, eye_close)

    psd = PSDImage.new("RGBA", size)      # RGBA 文件才會把透明度存成圖層本身的 alpha（RGB 會變成遮罩）
    for l in placed:
        psd.append(PixelLayer.frompil(l["im"], psd, out_name(l["name"]), l["y"], l["x"]))
    psd.save(args.out)

    meta = dict(source_region=region, scale=so, canvas=size, eye_close=eye_info,
                layers=[f"{base(l['name'])}（{l['name']}）" for l in placed],
                note="畫布像素 = (原圖座標 - source_region 左上) × scale")
    Path(args.out).with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", args.out, "canvas", size, "layers", len(placed), "roll", eye_info and eye_info["roll_deg"])


if __name__ == "__main__":
    main()
