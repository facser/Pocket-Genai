"""產生《d20 法典》Krea 2 工作流：照搬千禧年系列的配方（Krea 2 Turbo＋5 個 LoRA＋三段細化），
起始畫面改成我們的程式版面底圖（圖生圖）。只用 ComfyUI 內建節點。
用法：python build_workflow_krea2.py → d20codex_krea2_workflow.json、prompts_krea2.md
"""
import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "prompts"))  # 提示詞在 ../prompts/
from prompts_krea2 import WORKS, positive

LORAS = [  # 檔名, 權重（千禧年系列公開的權重）
    ("krea2/krea2-masterpieces-v51.safetensors", 1.0),
    ("krea2/si_(wooupp)_000001000.safetensors", 0.60),
    ("krea2/z3zz4-k2-5_c1-st6000.safetensors", 0.35),
    ("krea2/houtei9_style_8000.safetensors", 0.25),
    ("krea2/Detailer-KREA2.safetensors", 0.50),
]
SEED = 20261211

nodes, links = [], []


def node(nid, ntype, pos, size, inputs=(), outputs=(), widgets=(), title=None):
    n = {"id": nid, "type": ntype, "pos": list(pos), "size": list(size), "flags": {}, "order": nid, "mode": 0,
         "inputs": [{"name": a, "type": b, "link": None} for a, b in inputs],
         "outputs": [{"name": a, "type": b, "links": [], "slot_index": i} for i, (a, b) in enumerate(outputs)],
         "properties": {"Node name for S&R": ntype}, "widgets_values": list(widgets)}
    if title:
        n["title"] = title
    nodes.append(n)


def link(src, s_slot, dst, d_slot):
    lid = len(links) + 1
    s = next(n for n in nodes if n["id"] == src)
    d = next(n for n in nodes if n["id"] == dst)
    s["outputs"][s_slot]["links"].append(lid)
    d["inputs"][d_slot]["link"] = lid
    links.append([lid, src, s_slot, dst, d_slot, s["outputs"][s_slot]["type"]])


M, C, V, LAT, IMG, COND = "MODEL", "CLIP", "VAE", "LATENT", "IMAGE", "CONDITIONING"
node(1, "UNETLoader", (0, 0), (380, 90), outputs=[("MODEL", M)],
     widgets=["krea2_turbo_fp8_scaled.safetensors", "default"], title="底模 Krea 2 Turbo FP8")
node(2, "CLIPLoader", (0, 130), (380, 110), outputs=[("CLIP", C)],
     widgets=["qwen3vl_4b_fp8_scaled.safetensors", "krea2", "default"], title="文字編碼器 Qwen3-VL 4B")
node(3, "VAELoader", (0, 280), (380, 60), outputs=[("VAE", V)], widgets=["qwen_image_vae.safetensors"])
for i, (name, w) in enumerate(LORAS):  # 節點 4–8：LoRA 串接
    node(4 + i, "LoraLoaderModelOnly", (420, i * 110), (380, 82), inputs=[("model", M)], outputs=[("MODEL", M)],
         widgets=[name, w], title=f"LoRA {i + 1}／5（權重 {w}）")
node(9, "CLIPTextEncode", (840, 0), (560, 420), inputs=[("clip", C)], outputs=[("CONDITIONING", COND)],
     widgets=[positive("01")], title="正向提示詞（預設＝作品 01，其他見 prompts_krea2.md）")
node(10, "ConditioningZeroOut", (840, 460), (300, 30), inputs=[("conditioning", COND)], outputs=[("CONDITIONING", COND)],
     title="CFG 1：反向條件歸零")
node(11, "LoadImage", (0, 380), (380, 340), outputs=[("IMAGE", IMG), ("MASK", "MASK")],
     widgets=["k2_plate_01.png", "image"], title="版面底圖 k2_plate_XX.png")
node(12, "VAEEncode", (840, 540), (220, 50), inputs=[("pixels", IMG), ("vae", V)], outputs=[("LATENT", LAT)])
node(13, "KSampler", (1440, 0), (340, 262),
     inputs=[("model", M), ("positive", COND), ("negative", COND), ("latent_image", LAT)], outputs=[("LATENT", LAT)],
     widgets=[SEED, "randomize", 12, 1.0, "er_sde", "simple", 0.88],
     title="① 一採 ER-SDE 12 步（denoise 0.88；改 1.0＝不參考底圖）")
node(14, "VAEDecode", (1440, 300), (220, 50), inputs=[("samples", LAT), ("vae", V)], outputs=[("IMAGE", IMG)])
node(15, "SaveImage", (1440, 390), (340, 280), inputs=[("images", IMG)], widgets=["d20codex_k2/1_stage1"],
     title="一採結果（先看這張抽卡）")
node(16, "ImageScaleBy", (1820, 0), (300, 82), inputs=[("image", IMG)], outputs=[("IMAGE", IMG)],
     widgets=["nearest-exact", 1.25], title="② 像素放大 1.25 倍")
node(17, "VAEEncode", (1820, 120), (220, 50), inputs=[("pixels", IMG), ("vae", V)], outputs=[("LATENT", LAT)])
node(18, "KSampler", (2160, 0), (340, 262),
     inputs=[("model", M), ("positive", COND), ("negative", COND), ("latent_image", LAT)], outputs=[("LATENT", LAT)],
     widgets=[SEED, "fixed", 8, 1.0, "euler", "simple", 0.35], title="② 二採 Euler 8 步（denoise 0.35）")
node(19, "VAEDecode", (2160, 300), (220, 50), inputs=[("samples", LAT), ("vae", V)], outputs=[("IMAGE", IMG)])
node(20, "SaveImage", (2160, 390), (340, 280), inputs=[("images", IMG)], widgets=["d20codex_k2/2_stage2"])
node(21, "KSampler", (2540, 0), (340, 262),
     inputs=[("model", M), ("positive", COND), ("negative", COND), ("latent_image", LAT)], outputs=[("LATENT", LAT)],
     widgets=[SEED, "fixed", 6, 1.0, "euler", "simple", 0.15], title="③ 三採 Euler 6 步（denoise 0.15）")
node(22, "VAEDecode", (2540, 300), (220, 50), inputs=[("samples", LAT), ("vae", V)], outputs=[("IMAGE", IMG)])
node(23, "ImageScaleToMaxDimension", (2540, 390), (300, 82), inputs=[("image", IMG)], outputs=[("IMAGE", IMG)],
     widgets=["lanczos", 3840], title="長邊放大到 3840")
node(24, "SaveImage", (2540, 510), (340, 280), inputs=[("images", IMG)], widgets=["d20codex_k2/3_final4k"])
node(25, "Note", (0, 760), (800, 300), widgets=[
    "《d20 法典》Krea 2 版使用方式\n"
    "配方照搬千禧年系列：Krea 2 Turbo FP8＋5 個 LoRA（權重相同）＋三段細化（ER-SDE 12 → ×1.25 Euler 8 / 0.35 → Euler 6 / 0.15）→ 長邊 3840。\n"
    "差別：一採從我們的版面底圖出發（denoise 0.88），讓版面骨架一致。\n\n"
    "1. 一採的 seed 是 randomize：連按幾次 Queue 抽卡，挑到好的再把 seed 改成 fixed 細修。\n"
    "2. 版面太死板、人物太僵 → 一採 denoise 調到 0.92～1.0（1.0＝完全照提示詞，等同千禧年原做法）。\n"
    "3. 版面跑掉 → 一採 denoise 降到 0.80～0.85。\n"
    "4. 換作品：底圖換 k2_plate_XX，正向提示詞換成 prompts_krea2.md 對應段落。\n"
    "5. 盲測：LoRA 節點選取後按 Ctrl+B 可暫時略過，比較有無某個 LoRA 的差別。"
], title="📜 使用說明")

link(1, 0, 4, 0)
for i in range(4, 8):
    link(i, 0, i + 1, 0)
link(2, 0, 9, 0); link(9, 0, 10, 0)
link(11, 0, 12, 0); link(3, 0, 12, 1)
for ks, lat_src in ((13, 12), (18, 17), (21, 18)):
    link(8, 0, ks, 0); link(9, 0, ks, 1); link(10, 0, ks, 2); link(lat_src, 0, ks, 3)
link(13, 0, 14, 0); link(3, 0, 14, 1); link(14, 0, 15, 0)
link(14, 0, 16, 0); link(16, 0, 17, 0); link(3, 0, 17, 1)
link(18, 0, 19, 0); link(3, 0, 19, 1); link(19, 0, 20, 0)
link(21, 0, 22, 0); link(3, 0, 22, 1); link(22, 0, 23, 0); link(23, 0, 24, 0)

wf = {"last_node_id": 25, "last_link_id": len(links), "nodes": nodes, "links": links, "groups": [], "config": {},
      "extra": {"ds": {"scale": 0.6, "offset": [40, 40]}}, "version": 0.4}
here = Path(__file__).parent
(here / "d20codex_krea2_workflow.json").write_text(json.dumps(wf, ensure_ascii=False, indent=1), encoding="utf-8")

import prompts_krea2
prompts_krea2.main()  # 提示詞 .md 寫到 ../prompts/prompts_krea2.md
print("nodes", len(nodes), "links", len(links), "prompt01 chars", len(positive("01")))
