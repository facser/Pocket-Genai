# 去掉角色的海報背景：用綁定 PSD 所有可見圖層的聯集當遮罩（換回原圖座標、外擴幾像素），OpenCV 補畫。
# 動態角色疊在這張背景上，頭髮飄動或眨眼時就不會露出原本畫在背景上的角色。
# 用法（在倉庫根目錄）：python weeks/w12/workflow/make_bg.py <原始海報資料夾> [角色 key ...]
#   原始海報是 Krea 2 出的全尺寸 PNG（太大，不放進倉庫），檔名見下面的 CH。
#   輸出：weeks/w12/img/bg-<key>.webp（動態海報背景）、cast/img/<key>-bg.webp（人物誌卡面背景）
# 需要：numpy、opencv-python、Pillow、psd-tools；綁定 PSD 在 live2d/engine/models/<key>.psd
import json, pathlib, sys, time
import numpy as np, cv2
from PIL import Image
from psd_tools import PSDImage
ROOT = pathlib.Path(__file__).resolve().parents[3]; MOD = ROOT / 'live2d/engine/models'
if len(sys.argv) < 2: sys.exit(__doc__ or '用法：python make_bg.py <原始海報資料夾> [key ...]')
SRC = pathlib.Path(sys.argv[1])
CH = {'garaele': '嘉蕾兒修女1.png', 'agatha': '阿嘉莎.png', 'halia': '哈莉亞.png', 'venomfang': '毒牙（綠龍擬人）.png', 'tymora': '幸運女神擬人.png', 'forge': '法術熔爐擬人.png'}
CARD = {  # 人物誌卡面（3:4）在原圖上的左緣 x
    'halia': 1365, 'garaele': 955, 'agatha': 1434, 'venomfang': 1453, 'tymora': 1338, 'forge': 1453}
def pushpull(img, w):
    """遮罩內的像素由周圍已知顏色平滑擴散補滿（影像金字塔 push-pull）。"""
    levels = []; cur, cw_ = img * w[..., None], w.copy()
    while min(cur.shape[:2]) > 4:
        levels.append((cur, cw_))
        cur = cv2.pyrDown(cur); cw_ = cv2.pyrDown(cw_)
    est = cur / np.maximum(cw_, 1e-6)[..., None]
    for c, cw2 in reversed(levels):
        up = cv2.resize(est, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = np.clip(cw2 * 4, 0, 1)[..., None]
        est = (c / np.maximum(cw2, 1e-6)[..., None]) * a + up * (1 - a)
    return est
only = sys.argv[2:] or list(CH)
for key in only:
    t0 = time.time()
    po = np.array(Image.open(SRC / CH[key]).convert('RGB')); H, W = po.shape[:2]
    j = json.load(open(MOD / f'{key}.json', encoding='utf-8')); sx, sy, sw, sh = j['source_region']; s = j['scale']
    psd = PSDImage.open(MOD / f'{key}.psd'); CW, CH_ = psd.size
    a = np.zeros((CH_, CW), np.float32)
    for l in psd.descendants():
        if l.is_group() or not l.visible or l.name == 'eye_close': continue
        t = np.array(l.topil().convert('RGBA'))[..., 3].astype(np.float32) / 255
        x0, y0 = l.left, l.top; x1, y1 = min(CW, x0 + t.shape[1]), min(CH_, y0 + t.shape[0])
        cx0, cy0 = max(0, x0), max(0, y0)
        a[cy0:y1, cx0:x1] = np.maximum(a[cy0:y1, cx0:x1], t[cy0 - y0:y1 - y0, cx0 - x0:x1 - x0])
    # 畫布 → 原圖座標
    ow, oh = round(CW / s), round(CH_ / s)
    big = cv2.resize(a, (ow, oh), interpolation=cv2.INTER_LINEAR)
    m = np.zeros((H, W), np.uint8)
    X0, Y0 = round(sx), round(sy); X1, Y1 = min(W, X0 + ow), min(H, Y0 + oh)
    m[Y0:Y1, X0:X1] = (big[:Y1 - Y0, :X1 - X0] > 0.08).astype(np.uint8) * 255
    k = max(3, round(W / 3840 * 7)) | 1
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 2 + 1, k * 2 + 1)))
    # 半解析度補畫，再放大貼回遮罩內；遮罩邊緣羽化
    fill = pushpull(po.astype(np.float32), (m == 0).astype(np.float32))
    # 補上一點原圖的紙紋顆粒，避免補畫區太平滑
    grain = po.astype(np.float32) - cv2.GaussianBlur(po.astype(np.float32), (0, 0), 1.2)
    grain = np.roll(grain, (H // 7, W // 5), (0, 1)) * 0.35
    fill = fill + grain
    feather = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), k * 0.6)[..., None]
    out = (po * (1 - feather) + fill * feather).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(out)
    sheet = im.copy(); sheet.thumbnail((2400, 2400), Image.LANCZOS); sheet.save(ROOT / f'weeks/w12/img/bg-{key}.webp', quality=84, method=6)
    cw = round(H * 3 / 4); x0 = CARD[key]
    im.crop((x0, 0, x0 + cw, H)).resize((900, 1200), Image.LANCZOS).save(ROOT / f'cast/img/{key}-bg.webp', quality=84, method=6)
    print(key, f'{time.time() - t0:.1f}s', 'mask %', round((m > 0).mean() * 100, 1))
