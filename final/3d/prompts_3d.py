"""3D 用的 A 字站姿與道具提示詞（Krea 2，接 B 組人物誌工作流）。
和人物誌的差別：
- 站姿改成 A 字（手臂離身體約 45 度、空手），Mixamo 自動綁骨架才準；
- 光線改成平均的正面棚燈：圖生 3D 會把光影「烤」進貼圖，人物誌那種強烈主光＋輪廓光會變成貼圖上洗不掉的亮暗；
- 背景改成平的中灰，方便去背；
- 劍、盾、彎刀另外各出一張正面道具圖，轉成 3D 後掛在手骨上，不跟著手臂變形。
用法：python prompts_3d.py <b_portrait_workflow.json> → apose_workflow.json、prompts_3d.md
"""
import copy
import json
import sys
from pathlib import Path

STYLE = (
    "Painterly semi-realistic fantasy character model reference, like a hand-painted character sheet made for a 3D modeler "
    "of a premium tabletop role-playing game. Oil-paint and gouache texture with clean, readable forms, believable anatomy and "
    "adult proportions, weathered materials."
)
STYLE_PROP = (
    "Painterly semi-realistic fantasy prop reference, like a hand-painted item sheet made for a 3D modeler of a premium tabletop "
    "role-playing game. Oil-paint and gouache texture with clean, readable forms, weathered materials."
)
APOSE = (
    "Layout: vertical 3:4, a single full-body front view for 3D modeling. The character stands straight in a relaxed A-pose: "
    "facing the camera squarely, symmetrical, arms straight and held away from the body at about 45 degrees, hands open and empty "
    "with the fingers slightly apart, palms facing the thighs, feet shoulder-width apart and flat on the ground. The whole figure is "
    "visible from the top of the head to the feet: the top of the head about 5 percent below the top edge and the feet about 5 percent "
    "above the bottom edge, nothing cropped. Arms, legs and torso are clearly separated, with background visible between them. "
    "Camera at chest height with a long lens, almost no perspective distortion."
)
LIGHT = (
    "Lighting: soft, even, neutral studio light from the front, no strong cast shadows, no rim light, no colored light, "
    "so the true colors of every material read clearly."
)
BG = "Background: plain flat mid-grey studio background, no floor texture, no scene and no props; only a faint contact shadow under the feet."
BG_PROP = "Background: plain flat mid-grey studio background, no surface, no scene, no other objects."
NO = (
    "The image contains no text, no letters, no numbers (emblems have blank faces), no signature, no watermark and no logo. "
    "Not anime, not chibi, no plastic 3D render, no extra fingers, no cropped head or feet."
)
NO_CHAR = NO + " Nothing in the hands: no weapon, no shield, no scabbard, no bag."
NO_PROP = NO + " Only the one object, no hands, no character."

ITEMS = {
    "aiden-apose": ("艾登・瓦倫（A 字站姿）", "\n\n".join([
        STYLE, APOSE,
        "Character: Aiden Varen, a young human fighter in his mid twenties, lean and youthful: short dark brown hair with shaved sides, "
        "light stubble, amber eyes, a clearly visible thin pale scar cutting vertically through his left eyebrow, a calm, determined expression. "
        "Slate-steel plate armor with dark brown leather joints; in the center of the breastplate a raised gold emblem shaped like a twenty-sided die, "
        "its faces blank and smooth. A short crimson half-cape is fastened on ONLY his left shoulder, which is on the right side of the image, "
        "and hangs straight down behind the arm without covering it; his right shoulder, on the left side of the image, shows bare steel. "
        "Steel gauntlets, a brown leather belt, articulated steel greaves and worn brown leather boots.",
        LIGHT, BG,
        "Palette: steel grey, arcane crimson, legendary gold, dark leather brown.",
        NO_CHAR,
    ])),
    "goblin-apose": ("克拉格莫哥布林（A 字站姿）", "\n\n".join([
        STYLE, APOSE,
        "Character: a Cragmaw goblin, small and wiry, about three and a half feet tall with a slightly large head: long pointed ears angled "
        "out to the sides, a flat nose, a sly closed-mouth grin showing a few small sharp teeth, sulfur-yellow eyes, mottled grey-green skin. "
        "Ragged layered hide armor over a leather jerkin bound with cord, a short quiver of black-feathered arrows strapped tight to its back, "
        "cloth wrappings on the shins, bare clawed feet.",
        LIGHT, BG,
        "Palette: mottled grey-green skin, dirty hide brown, dark leather, bone white, sulfur-yellow eyes.",
        NO_CHAR,
    ])),
    "aiden-sword": ("艾登的長劍（道具）", "\n\n".join([
        STYLE_PROP,
        "Layout: vertical 3:4 prop sheet for 3D modeling. One sword standing exactly vertical with the point down, centered, the flat of the "
        "blade facing the camera, the whole sword visible from pommel to tip with wide margins, no perspective distortion.",
        "Object: a plain, well-used arming longsword: a straight double-edged blade of grey steel with one fuller, a straight cross guard of "
        "dark steel, a grip wrapped in dark brown leather and a round steel pommel. No engraving.",
        LIGHT, BG_PROP,
        "Palette: steel grey, dark iron, leather brown.",
        NO_PROP,
    ])),
    "aiden-shield": ("艾登的圓盾（道具）", "\n\n".join([
        STYLE_PROP,
        "Layout: vertical 3:4 prop sheet for 3D modeling. One round shield seen straight from the front, a perfect circle, centered, about "
        "80 percent of the image width, no perspective distortion.",
        "Object: a round wooden shield painted crimson, with a gold-painted metal rim and a raised gold emblem in the center shaped like a "
        "twenty-sided die, its faces blank and smooth. Worn paint and a few scratches.",
        LIGHT, BG_PROP,
        "Palette: arcane crimson, legendary gold, dark iron.",
        NO_PROP,
    ])),
    "goblin-scimitar": ("哥布林彎刀（道具）", "\n\n".join([
        STYLE_PROP,
        "Layout: vertical 3:4 prop sheet for 3D modeling. One short curved scimitar standing vertical with the point up, centered, the flat "
        "of the blade facing the camera, the whole weapon visible with wide margins, no perspective distortion.",
        "Object: a crude goblin scimitar: a short curved blade of dark, pitted iron with a notched edge, a simple bent cross guard and a grip "
        "wrapped in dirty rags.",
        LIGHT, BG_PROP,
        "Palette: dark pitted iron, rust brown, dirty rag grey.",
        NO_PROP,
    ])),
}


def main(template):
    here = Path(__file__).parent
    w = json.loads(Path(template).read_text(encoding="utf-8"))
    w = copy.deepcopy(w)
    for n in w["nodes"]:
        if n["id"] == 9:
            n["widgets_values"][0] = ITEMS["aiden-apose"][1]
            n["title"] = "正向提示詞（預設＝艾登 A 字站姿，其他見 prompts_3d.md）"
        elif n["id"] == 13:  # 一採 denoise 1.0：底圖只決定尺寸，站姿完全照提示詞
            n["widgets_values"][-1] = 1.0
            n["title"] = "① 一採 ER-SDE 12 步（denoise 1.0）"
        elif n["type"] == "SaveImage":
            n["widgets_values"][0] = n["widgets_values"][0].replace("d20cast_b/portrait", "d20_3d/apose")
        elif n["type"] == "Note":
            n["widgets_values"][0] = (
                "3D 用・A 字站姿工作流（由 B 組 portrait 工作流改來）\n"
                "只改三件事：提示詞換成 A 字站姿／道具、一採 denoise 1.0、輸出到 output/d20_3d/。\n"
                "LoRA 開關、取樣配方與人物誌相同。\n"
                "挑圖：手臂和身體之間要看得到背景、手是空的、雙腳都在畫面內、臉朝正前方。\n"
                "一採就夠用（1440×1920），不用跑 3840。挑好的圖存成 ComfyUI/input/d20_3d/<key>.png。"
            )
    (here / "apose_workflow.json").write_text(json.dumps(w, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    md = ["# 3D 用提示詞（A 字站姿與道具）", "",
          "全部接 `apose_workflow.json`（B 組人物誌工作流改成 denoise 1.0）。挑好的一採圖存成 `ComfyUI/input/d20_3d/<key>.png`。", ""]
    for k, (name, text) in ITEMS.items():
        md += [f"## {k}　{name}", "", "```", text, "```", ""]
    (here / "prompts_3d.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print("ok", here / "apose_workflow.json", here / "prompts_3d.md")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[2] / "weeks/w12/workflow/b_portrait_workflow.json"))
