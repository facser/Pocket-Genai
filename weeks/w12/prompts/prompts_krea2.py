"""《d20 法典》Krea 2 版提示詞：自然語言長描述（Krea 2 用 Qwen 讀提示詞，長句比標籤有效）。

Krea 2 Turbo 用 CFG 1，反向提示詞不起作用，所以「不要什麼」直接寫在正向提示詞最後。
"""

SERIES = (
    "Exhibition-grade fantasy editorial poster, a limited-edition art print from a museum show. "
    "Refined anime-style illustration with delicate fine line art, combined with an ink-drawn tabletop battle map "
    "and glowing d20 sacred geometry. Mixed media: soft watercolor washes, dry-brush ink, touches of gold leaf, "
    "visible cotton paper grain."
)

LAYOUT_POSTER = (
    "Layout: an aged warm-ivory parchment border frames the whole image, with visible fibers and faint gold-foil embossing, "
    "and a small dark red wax seal without lettering in the lower right corner. Across the middle lies a large deep ink-navy "
    "battle-map panel, tilted about five degrees, with torn dry-brush edges and an ultra-fine faint square grid. "
    "Behind the character's head floats a huge wireframe icosahedron, the shape of a twenty-sided die, drawn in ultra-thin "
    "ivory-gold lines inside a thin circle with twenty tiny tick marks, glowing softly. "
    "The character stands center-right, facing the viewer, large in the frame; her hair and clothing break out of the dark "
    "panel and overlap the parchment border, creating depth. "
    "The left half of the panel holds the rule diagram described below, glowing, with empty dark space around it. "
    "On the right, small floating cards: a dark circular card with fine concentric rings in the upper right, and a blank "
    "parchment card with a smaller line-art sketch card overlapping it in the lower right."
)

LAYOUT_CARD = (
    "Layout, vertical 4:5 learning card: the tilted dark battle-map panel and the character occupy only the upper sixty percent; "
    "the lower forty percent is a large calm empty area of warm parchment reserved for text. The wireframe icosahedron floats "
    "behind the character's head, one small dark circular card in the upper right, a wax seal at the bottom right."
)

LAYOUT_COVER = (
    "Layout, vertical 2:3 book cover: the top fifteen percent is an empty band of plain parchment reserved for a title. "
    "Below it the tilted dark battle-map panel, with the character enlarged to fill the lower three quarters, "
    "the wireframe icosahedron behind the head, one small line-art sketch card on the right, a wax seal at the bottom right."
)

RENDER = (
    "Rendering: luminous gem-like eyes with layered highlights, backlit hair strands with soft rim light, translucent glowing "
    "fabric, intricate gold embroidery, clean line-art armor and ornaments with minimal highlights. Key light comes from the "
    "glowing rule diagram on the left, rim light from the icosahedron behind. High contrast between the bright parchment, "
    "the dark navy panel and the glowing gold lines."
)

AVOID = (
    "The image contains no text, no letters, no numbers (every die face is blank), no formulas, no signature, no watermark and no logo. "
    "No angel halo ring above the head. No 3D plastic render, no muddy grey-green tones, no orange or peach color cast, "
    "no neon colors, no extra fingers."
)

CHARACTERS = {
    "pocket_dm": (
        "Pocket DM, the personified AI dungeon master: a young woman with a proud, slightly smug confident smile. "
        "Waist-length straight hair that fades from silver-white at the roots to amber-gold at the tips, blunt bangs, "
        "one thin braid on her left side. Heterochromia: her right eye is gold with a tiny glowing twenty-sided-die "
        "pattern in the pupil, her left eye is deep blue. She wears a high-collared midnight-blue short capelet lined with "
        "a starry night-sky pattern, over a layered ivory-white robe with intricate gold embroidery and lace trim; a small "
        "gold pendant shaped like a folding game-master screen hangs at her waist. She holds an open campaign journal with "
        "glowing pages in her left arm."
    ),
    "aiden": (
        "Aiden Varen, a human knight in his twenties: short dark brown hair with shaved sides, light stubble, amber eyes, "
        "a thin scar through his left eyebrow, a determined expression. Slate-steel plate armor with dark brown leather "
        "joints and a gold d20 emblem in the center of the breastplate, a short crimson half-cape that covers ONLY his left shoulder; his right shoulder and right arm show bare steel armor with no cape on the right side. "
        "A longsword in his right hand, a round crimson shield with a gold d20 and gold trim on his left arm."
    ),
    "valde": (
        "Valde the Fallen Knight, an undead knight one head taller than a man: the same knight armor design as Aiden but blackened, rusted and battle-broken, "
        "the gold d20 emblem on his chest shattered into three pieces. He still wears a broken helmet: the left half of the "
        "visor is shattered away, revealing a gaunt, pale undead face with sunken cheeks and a hollow glowing crimson eye; "
        "no long flowing hair. a long tattered black cape, a two-handed greatsword with glowing red cracks."
    ),
}

WORKS = {
    "01": dict(
        file="01_pocket_dm_core_roll", aspect="21:9", layout=LAYOUT_POSTER, char="pocket_dm",
        diagram=("Rule diagram, the core roll: she stretches her right arm toward the left, and from her fingertip a floating "
                 "golden twenty-sided die launches a curved trail of light that crosses a glowing horizontal threshold line "
                 "drawn across the battle map."),
        palette="Palette: midnight blue, star gold, parchment white, ink black, faint cyan accents.",
    ),
    "02": dict(
        file="02_aiden_advantage", aspect="21:9", layout=LAYOUT_POSTER, char="aiden",
        diagram=("Rule diagram, advantage and disadvantage: he points his sword toward the left, and two twenty-sided dice fall "
                 "from the blade with trails of light, one blazing gold, the other dim and fading, above a smooth glowing "
                 "curve that rises across the battle map."),
        palette="Palette: arcane crimson, steel grey, legendary gold, ink black, bone white.",
    ),
    "03": dict(
        file="03_valde_death_saves", aspect="21:9", layout=LAYOUT_POSTER, char="valde",
        diagram=("Rule diagram, death saving throws: he reaches his left hand toward the left, where three golden orbs and three "
                 "crimson orbs orbit a shattered twenty-sided-die emblem; two of the crimson orbs are lit, embers drift around."),
        palette="Palette: obsidian, ash grey, crimson, faded gold, cold moon white.",
    ),
    "04": dict(
        file="04_aiden_card", aspect="4:5", layout=LAYOUT_CARD, char="aiden",
        diagram=("Rule diagram, advantage: two twenty-sided dice fall beside him with trails of light, one blazing gold, "
                 "the other dim and fading."),
        palette="Palette: arcane crimson, steel grey, legendary gold, ink black, bone white.",
    ),
    "05": dict(
        file="05_pocket_dm_cover", aspect="2:3", layout=LAYOUT_COVER, char="pocket_dm",
        diagram=("She opens the glowing campaign journal and small glowing twenty-sided dice fly up out of its pages."),
        palette="Palette: midnight blue, star gold, parchment white, ink black, faint cyan accents.",
    ),
}


def positive(work_id):
    w = WORKS[work_id]
    layout = w["layout"] if w["char"] == "pocket_dm" else w["layout"].replace("her hair and clothing", "his hair and cape")
    return "\n\n".join([SERIES, layout, "Character: " + CHARACTERS[w["char"]], w["diagram"], RENDER, w["palette"], AVOID])


# 作品對照：01 定案為 weeks/w12/img/work-00-pocket-dm.webp（系列封面人物）；
# 02–05（艾登、瓦爾德、學習圖卡、封面）是同一輪的試作，之後改走「失落礦坑」角色陣容，沒有用在作品集。
USED = {"01": "weeks/w12/img/work-00-pocket-dm.webp"}


def main():
    from pathlib import Path
    md = ["# 《d20 法典》Krea 2 版提示詞（整段貼到工作流的「正向提示詞」）", "",
          "工作流：`../workflow/d20codex_krea2_workflow.json`；底圖由 `../workflow/make_plates_krea2.py` 產生。",
          "A 組角色海報（prompts_cast.md）與 B 組的 Pocket DM 角色卡都沿用這裡的版面、渲染與禁止事項。", ""]
    for k, w in WORKS.items():
        note = f"→ 定案：`{USED[k]}`" if k in USED else "→ 試作，未用在作品集"
        md += [f"## {k}　{w['file']}（{w['aspect']}，底圖 k2_plate_{k}.png）{note}", "", "```", positive(k), "```", ""]
    out = Path(__file__).with_name("prompts_krea2.md")
    out.write_text("\n".join(md), encoding="utf-8", newline="\n")
    print("ok", out)


if __name__ == "__main__":
    main()
