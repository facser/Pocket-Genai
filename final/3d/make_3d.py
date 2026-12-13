"""圖 → 帶 PBR 貼圖的 3D 模型（Hunyuan3D-2.1），給 4090（24 GB）用。
形狀約 10 GB、貼圖約 21 GB，一起載入要 29 GB，所以拆成兩個獨立程序：先把所有圖做成白模，結束程序釋放顯存，再一張張上貼圖。

用法（放在 Hunyuan3D-2.1 資料夾裡，由 setup_hy3d.sh 複製過去）：
  python make_3d.py <ComfyUI>/input/d20_3d/*.png --out <ComfyUI>/output/d20_3d/3d   （平常用 run_3d.sh 呼叫）
  bash d20_3d/run_3d.sh aiden-apose --stage paint   # 只重跑貼圖
每張圖 <key>.png 會輸出：
  <key>_rgba.png       去背後送進模型的圖
  <key>_white.glb      白模（已清掉浮點、退化面，減到 --faces 面）
  <key>_textured.glb   帶貼圖的模型 ← 帶回來這個
  <key>_textured.obj   同上的 OBJ 版（附 .mtl 與貼圖）
  run_<stage>.json     參數、耗時、版本，寫報告用
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent
MODEL = "tencent/Hunyuan3D-2.1"


def args_parser():
    p = argparse.ArgumentParser()
    p.add_argument("images", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--stage", choices=["all", "shape", "paint"], default="all")
    p.add_argument("--seed", type=int, default=20261211)
    p.add_argument("--steps", type=int, default=50, help="形狀取樣步數")
    p.add_argument("--octree", type=int, default=384, help="形狀解析度（256 粗、384 標準、512 細）")
    p.add_argument("--faces", type=int, default=40000, help="白模減面上限；遊戲與 Mixamo 用 2～4 萬面就夠")
    p.add_argument("--views", type=int, default=6, help="貼圖視角數 6～9")
    p.add_argument("--res", type=int, default=512, help="貼圖多視角解析度 512 或 768")
    return p


def setup_paths():
    os.chdir(REPO)  # 官方設定檔都是相對於 repo 根目錄的路徑
    sys.path[:0] = [str(REPO / "hy3dshape"), str(REPO / "hy3dpaint")]


def log(stage, out, rows, a, t0):
    import torch
    info = {"stage": stage, "model": MODEL, "seed": a.seed, "steps": a.steps, "octree": a.octree, "faces": a.faces,
            "views": a.views, "res": a.res, "seconds": round(time.time() - t0, 1), "torch": torch.__version__,
            "gpu": torch.cuda.get_device_name(0), "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 2**30, 1),
            "items": rows}
    (out / f"run_{stage}.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=1))


def shape(a, out):
    setup_paths()
    import torch
    from PIL import Image
    from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
    from hy3dshape.rembg import BackgroundRemover
    from hy3dshape import DegenerateFaceRemover, FaceReducer, FloaterRemover

    t0 = time.time()
    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(MODEL)
    rembg = BackgroundRemover()
    rows = []
    for img in a.images:
        key, t1 = Path(img).stem, time.time()
        im = Image.open(img)
        if im.mode != "RGBA" or im.getextrema()[3][0] == 255:  # 沒有透明度 → 去背
            im = rembg(im.convert("RGB"))
        im.save(out / f"{key}_rgba.png")
        kw = dict(image=im, num_inference_steps=a.steps, octree_resolution=a.octree, num_chunks=20000,
                  generator=torch.manual_seed(a.seed))
        try:
            mesh = pipe(**kw)[0]
        except TypeError as e:  # 版本差異：不認得某個參數就退回預設
            print("!! 參數不相容，改用預設參數：", e)
            mesh = pipe(image=im)[0]
        raw = len(mesh.faces)
        for fix in (FloaterRemover(), DegenerateFaceRemover()):
            mesh = fix(mesh)
        mesh = FaceReducer()(mesh, max_facenum=a.faces)
        mesh.export(out / f"{key}_white.glb")
        rows.append({"key": key, "faces_raw": raw, "faces": len(mesh.faces), "seconds": round(time.time() - t1, 1)})
        print(f"== {key}: {raw} → {len(mesh.faces)} 面，{rows[-1]['seconds']} 秒")
    log("shape", out, rows, a, t0)


def paint(a, out):
    setup_paths()
    for mod in ("torchvision_fix", "utils.torchvision_fix"):  # basicsr 和新版 torchvision 的相容修正
        try:
            __import__(mod, fromlist=["apply_fix"]).apply_fix()
            break
        except Exception:
            pass
    try:  # bpy（Blender）只用在 OBJ → GLB；沒裝就放一個空模組讓 import 過，改用 trimesh 轉
        import bpy  # noqa: F401
        have_bpy = True
    except ImportError:
        import types
        sys.modules["bpy"] = types.ModuleType("bpy")
        have_bpy = False
        print("== 沒有 bpy：GLB 改由 trimesh 轉換")
    from textureGenPipeline import Hunyuan3DPaintConfig, Hunyuan3DPaintPipeline

    t0 = time.time()
    conf = Hunyuan3DPaintConfig(a.views, a.res)
    conf.realesrgan_ckpt_path = "hy3dpaint/ckpt/RealESRGAN_x4plus.pth"
    conf.multiview_cfg_path = "hy3dpaint/cfgs/hunyuan-paint-pbr.yaml"
    conf.custom_pipeline = "hy3dpaint/hunyuanpaintpbr"
    pipe = Hunyuan3DPaintPipeline(conf)
    rows = []
    for img in a.images:
        key, t1 = Path(img).stem, time.time()
        white, rgba = out / f"{key}_white.glb", out / f"{key}_rgba.png"
        if not white.exists():
            print(f"!! {key}: 沒有 {white.name}，先跑 --stage shape")
            continue
        obj = pipe(mesh_path=str(white), image_path=str(rgba), output_mesh_path=str(out / f"{key}_textured.obj"),
                   save_glb=have_bpy)
        glb = Path(str(obj).replace(".obj", ".glb"))
        if not glb.exists():
            obj_to_glb(Path(obj), glb)
        rows.append({"key": key, "glb": glb.name if glb.exists() else None, "seconds": round(time.time() - t1, 1)})
        print(f"== {key}: {glb.name if glb.exists() else '沒有產生 glb，只有 ' + Path(obj).name}，{rows[-1]['seconds']} 秒")
    log("paint", out, rows, a, t0)


def obj_to_glb(obj, glb):
    """OBJ（＋MTL 的底色貼圖，和旁邊的 metallic／roughness 貼圖）→ GLB，不需要 Blender。
    glTF 的金屬粗糙度貼圖：G＝粗糙度、B＝金屬度。"""
    import numpy as np
    import trimesh
    from PIL import Image

    mesh = trimesh.load(obj, force="mesh", process=False)
    mat = mesh.visual.material
    if not isinstance(mat, trimesh.visual.material.PBRMaterial):
        mat = mat.to_pbr()
    base = mat.baseColorTexture
    find = lambda word: sorted(p for p in obj.parent.glob(obj.stem + "*") if word in p.stem.lower()
                               and p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    metal, rough = find("metal"), find("rough")
    if base is not None and (metal or rough):
        size = base.size
        ch = lambda files, fill: (np.asarray(Image.open(files[0]).convert("L").resize(size)) if files
                                  else np.full(size[::-1], fill, np.uint8))
        orm = np.dstack([np.full(size[::-1], 255, np.uint8), ch(rough, 200), ch(metal, 0)])
        mat.metallicRoughnessTexture = Image.fromarray(orm)
        mat.metallicFactor = 1.0 if metal else 0.0
        mat.roughnessFactor = 1.0
    mesh.visual.material = mat
    mesh.export(glb)
    print(f"   trimesh → {glb.name}（底色{'有' if base is not None else '沒有'}、金屬度{'有' if metal else '沒有'}、粗糙度{'有' if rough else '沒有'}）")


def main():
    a = args_parser().parse_args()
    a.images = [str(Path(p).expanduser().resolve()) for p in a.images]
    out = Path(a.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if a.stage == "all":  # 兩個階段各開一個程序，確保前一段的顯存完全釋放
        base = [sys.executable, str(Path(__file__).resolve()), *a.images, "--out", str(out), "--seed", str(a.seed),
                "--steps", str(a.steps), "--octree", str(a.octree), "--faces", str(a.faces),
                "--views", str(a.views), "--res", str(a.res)]
        for st in ("shape", "paint"):
            print(f"\n######## {st} ########", flush=True)
            subprocess.run(base + ["--stage", st], check=True)
        print(f"\n完成。帶回 {out}/*_textured.glb（和 run_*.json）")
    else:
        {"shape": shape, "paint": paint}[a.stage](a, out)


if __name__ == "__main__":
    main()
