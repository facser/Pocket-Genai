"""產生 B 組三個 Krea 2 工作流（只用 ComfyUI 內建節點），配方和 A 組相同：
一採 ER-SDE 12 步 → ×1.25 Euler 8 步 / 0.35 → Euler 6 步 / 0.15 → 長邊 3840。
差別在 LoRA 開關、底圖與一採 denoise。關掉的 LoRA 用「略過」狀態保留在畫面上，選取後 Ctrl+B 就能打開比較。
用法：python build_workflow_b.py → b_mascot_workflow.json、b_portrait_workflow.json、b_bestiary_workflow.json、prompts_cast_b.md
"""
import json
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "prompts"))  # 提示詞在 ../prompts/

from prompts_cast_b import CAST_B, positive

LORAS = [
    ("krea2/krea2-masterpieces-v51.safetensors", 1.0),
    ("krea2/si_(wooupp)_000001000.safetensors", 0.60),
    ("krea2/z3zz4-k2-5_c1-st6000.safetensors", 0.35),
    ("krea2/houtei9_style_8000.safetensors", 0.25),
    ("krea2/Detailer-KREA2.safetensors", 0.50),
]
SEED = 20261211
LINES = {  # 工作流 → (底圖, 一採 denoise, 每個 LoRA 的權重或 None＝略過, 預設提示詞, 說明)
    "mascot": ("b_plate_portrait.png", 1.0, [1.0, 0.60, 0.35, 0.25, 0.50], "pocket-dm",
               "Pocket DM 3:4 角色卡：A 組同一套 LoRA 與畫風。底圖只當畫布尺寸（denoise 1.0）。"),
    "portrait": ("b_plate_portrait.png", 0.92, [0.8, None, None, None, 0.50], "aiden",
                 "人物誌 3:4（艾登、托布倫、席達、剛德倫）與符文長劍：厚塗半寫實。\n"
                 "si_(wooupp)、z3zz4、houtei9 是少女畫風來源，預設略過；masterpieces 降到 0.8。\n"
                 "臉太小或太低 → denoise 降到 0.88；畫面太死 → 升到 0.96。"),
    "bestiary": ("b_plate_paper.png", 0.86, [0.6, None, None, None, 0.30], "goblin",
                 "怪物圖鑑 4:5：木刻版畫，黑墨＋一個強調色。底圖是舊紙，denoise 0.86 讓紙色留下來。\n"
                 "變成彩色插畫 → denoise 降到 0.80，或把 masterpieces 再降到 0.4；紙色不見 → 降 denoise。\n"
                 "刻線太細太乾淨 → 把 Detailer 也略過。"),
}
M, C, V, LAT, IMG, COND = "MODEL", "CLIP", "VAE", "LATENT", "IMAGE", "CONDITIONING"


def build(line):
    plate, den1, weights, default, note = LINES[line]
    nodes, links = [], []

    def node(nid, ntype, pos, size, inputs=(), outputs=(), widgets=(), title=None, mode=0):
        n = {"id": nid, "type": ntype, "pos": list(pos), "size": list(size), "flags": {}, "order": nid, "mode": mode,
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

    out = f"d20cast_b/{line}"
    node(1, "UNETLoader", (0, 0), (380, 90), outputs=[("MODEL", M)],
         widgets=["krea2_turbo_fp8_scaled.safetensors", "default"], title="底模 Krea 2 Turbo FP8")
    node(2, "CLIPLoader", (0, 130), (380, 110), outputs=[("CLIP", C)],
         widgets=["qwen3vl_4b_fp8_scaled.safetensors", "krea2", "default"], title="文字編碼器 Qwen3-VL 4B")
    node(3, "VAELoader", (0, 280), (380, 60), outputs=[("VAE", V)], widgets=["qwen_image_vae.safetensors"])
    for i, ((name, w0), w) in enumerate(zip(LORAS, weights)):
        off = w is None
        node(4 + i, "LoraLoaderModelOnly", (420, i * 110), (380, 82), inputs=[("model", M)], outputs=[("MODEL", M)],
             widgets=[name, w0 if off else w], mode=4 if off else 0,
             title=f"LoRA {i + 1}／5（{'已略過，Ctrl+B 打開' if off else f'權重 {w}'}）")
    node(9, "CLIPTextEncode", (840, 0), (560, 420), inputs=[("clip", C)], outputs=[("CONDITIONING", COND)],
         widgets=[positive(default)], title=f"正向提示詞（預設＝{CAST_B[default]['name']}，其他見 prompts_cast_b.md）")
    node(10, "ConditioningZeroOut", (840, 460), (300, 30), inputs=[("conditioning", COND)],
         outputs=[("CONDITIONING", COND)], title="CFG 1：反向條件歸零")
    node(11, "LoadImage", (0, 380), (380, 340), outputs=[("IMAGE", IMG), ("MASK", "MASK")],
         widgets=[plate, "image"], title=f"底圖 {plate}")
    node(12, "VAEEncode", (840, 540), (220, 50), inputs=[("pixels", IMG), ("vae", V)], outputs=[("LATENT", LAT)])
    node(13, "KSampler", (1440, 0), (340, 262),
         inputs=[("model", M), ("positive", COND), ("negative", COND), ("latent_image", LAT)], outputs=[("LATENT", LAT)],
         widgets=[SEED, "randomize", 12, 1.0, "er_sde", "simple", den1], title=f"① 一採 ER-SDE 12 步（denoise {den1}）")
    node(14, "VAEDecode", (1440, 300), (220, 50), inputs=[("samples", LAT), ("vae", V)], outputs=[("IMAGE", IMG)])
    node(15, "SaveImage", (1440, 390), (340, 280), inputs=[("images", IMG)], widgets=[out + "_1_stage1"],
         title="一採結果（先看這張抽卡）")
    node(16, "ImageScaleBy", (1820, 0), (300, 82), inputs=[("image", IMG)], outputs=[("IMAGE", IMG)],
         widgets=["nearest-exact", 1.25], title="② 像素放大 1.25 倍")
    node(17, "VAEEncode", (1820, 120), (220, 50), inputs=[("pixels", IMG), ("vae", V)], outputs=[("LATENT", LAT)])
    node(18, "KSampler", (2160, 0), (340, 262),
         inputs=[("model", M), ("positive", COND), ("negative", COND), ("latent_image", LAT)], outputs=[("LATENT", LAT)],
         widgets=[SEED, "fixed", 8, 1.0, "euler", "simple", 0.35], title="② 二採 Euler 8 步（denoise 0.35）")
    node(19, "VAEDecode", (2160, 300), (220, 50), inputs=[("samples", LAT), ("vae", V)], outputs=[("IMAGE", IMG)])
    node(20, "SaveImage", (2160, 390), (340, 280), inputs=[("images", IMG)], widgets=[out + "_2_stage2"])
    node(21, "KSampler", (2540, 0), (340, 262),
         inputs=[("model", M), ("positive", COND), ("negative", COND), ("latent_image", LAT)], outputs=[("LATENT", LAT)],
         widgets=[SEED, "fixed", 6, 1.0, "euler", "simple", 0.15], title="③ 三採 Euler 6 步（denoise 0.15）")
    node(22, "VAEDecode", (2540, 300), (220, 50), inputs=[("samples", LAT), ("vae", V)], outputs=[("IMAGE", IMG)])
    node(23, "ImageScaleToMaxDimension", (2540, 390), (300, 82), inputs=[("image", IMG)], outputs=[("IMAGE", IMG)],
         widgets=["lanczos", 3840], title="長邊放大到 3840")
    node(24, "SaveImage", (2540, 510), (340, 280), inputs=[("images", IMG)], widgets=[out + "_3_final4k"])
    node(25, "Note", (0, 760), (800, 300), widgets=[
        f"B 組・{line} 工作流\n{note}\n\n"
        "1. 一採 seed 是 randomize：連按幾次 Queue 抽卡，挑到好的把 seed 改成 fixed 再細修。\n"
        "2. 換角色：正向提示詞換成 prompts_cast_b.md 對應段落（表格標了每個角色用哪個工作流）。\n"
        "3. 輸出在 output/d20cast_b/，用 3_final4k 那張。"], title="📜 使用說明")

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
    return {"last_node_id": 25, "last_link_id": len(links), "nodes": nodes, "links": links, "groups": [], "config": {},
            "extra": {"ds": {"scale": 0.6, "offset": [40, 40]}}, "version": 0.4}


if __name__ == "__main__":
    here = Path(__file__).parent
    for line in LINES:
        (here / f"b_{line}_workflow.json").write_text(json.dumps(build(line), ensure_ascii=False, indent=1), encoding="utf-8")
        print("ok", line)
    runpy.run_path(str(here.parent / "prompts" / "prompts_cast_b.py"), run_name="__main__")
