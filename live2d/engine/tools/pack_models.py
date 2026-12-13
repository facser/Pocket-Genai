"""[d20] 把 models/*.psd 打包成 models/*.psd.js（gzip + base64），讓引擎在 file:// 直接開檔時也能用 <script> 載入模型。
用法：python tools/pack_models.py   （在 live2d/engine 目錄下執行；改過 PSD 後重跑一次）"""
import base64, gzip, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / 'models'
for psd in sorted(root.glob('*.psd')):
    data = base64.b64encode(gzip.compress(psd.read_bytes(), 9, mtime=0)).decode('ascii')
    js = f"(window.D20_PSD=window.D20_PSD||{{}})[{psd.name!r}]=\"{data}\";\n"
    out = psd.with_name(psd.name + '.js'); out.write_text(js, encoding='ascii')
    print(f'{out.name}: {psd.stat().st_size/1e6:.1f} MB -> {out.stat().st_size/1e6:.1f} MB')
