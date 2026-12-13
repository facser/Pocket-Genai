"""《失落的凡戴爾礦坑》B 組：A 組少女海報風以外的角色。

三條美術線，各一個工作流（build_workflow_b.py 產生）：
  mascot   ：Pocket DM 3:4 角色卡，沿用 A 組的 LoRA 與畫風（只是改成直式卡，沒有規則圖形）
  portrait ：人物誌 3:4（艾登、托布倫、席達、剛德倫）與道具（符文長劍）。厚塗半寫實奇幻肖像，
             拿掉偏少女畫風的 si_(wooupp)、houtei9、z3zz4 三個 LoRA
  bestiary ：怪物圖鑑 4:5。木刻、麻膠版畫：黑墨＋一個強調色，舊紙底圖做圖生圖
外觀依官方文字設定重新設計，不臨摹官方插圖；規則名稱只用 SRD 術語。
用法：python prompts_cast_b.py → prompts_cast_b.md
"""
from pathlib import Path

from prompts_krea2 import CHARACTERS  # Pocket DM 沿用 A 組設定

# ── mascot：Pocket DM，A 組畫風的直式角色卡 ─────────────────────────────
MASCOT_STYLE = (
    "Exhibition-grade fantasy character card illustration, a limited-edition art print. Refined anime-style "
    "illustration with delicate fine line art, soft watercolor washes, dry-brush ink, touches of gold leaf, visible "
    "cotton paper grain."
)
MASCOT_LAYOUT = (
    "Layout: vertical 3:4 full-body character standing illustration, the whole figure visible from the top of the head "
    "to the feet, facing the viewer, centered; the top of the head about 5 percent below the top edge, the feet about 6 "
    "percent above the bottom edge, nothing cropped. Behind her a deep midnight-blue night sky with faint constellations "
    "and a huge, very thin ivory-gold wireframe icosahedron, the shape of a twenty-sided die, glowing softly behind her "
    "upper body. Plain dark space around her, no parchment border, no cards, no frame."
)
MASCOT_RENDER = (
    "Rendering: luminous gem-like eyes with layered highlights, backlit hair strands with soft rim light, translucent "
    "glowing fabric, intricate gold embroidery. Key light from the glowing journal in her arm, rim light from the "
    "icosahedron behind."
)

# ── portrait：人物誌與道具，厚塗半寫實 ───────────────────────────────────
PORTRAIT_STYLE = (
    "Painterly semi-realistic fantasy character portrait, like a hand-painted character-select illustration in a "
    "premium tabletop role-playing book. Oil-paint and gouache texture with controlled brushwork: loose strokes in the background, smooth, clean rendering on faces and polished metal, believable "
    "anatomy and adult proportions, weathered materials, warm low-key lighting with a single strong key light and a cool "
    "rim light. Muted, earthy palette with one saturated accent."
)
PORTRAIT_LAYOUT = (
    "Layout: vertical 3:4 full-body character standing illustration, the whole figure visible from the top of the head "
    "to the boots, in a natural, slightly dynamic standing pose, three-quarter view, looking toward the viewer. The top "
    "of the head is about 5 percent below the top edge and the feet stand about 6 percent above the bottom edge on a "
    "simple floor with a soft contact shadow; nothing is cropped, including hands, weapon and feet. The face is clearly "
    "lit and readable. The background is a softly blurred, darker painted hint of the setting described below, kept "
    "simple so the silhouette reads clearly. No border, no frame."
)
PORTRAIT_AVOID = (
    "The image contains no text, no letters, no numbers (emblems and dice have blank faces), no signature, no watermark and no logo. Not anime, not chibi, "
    "no big glossy anime eyes, no plastic 3D render, no oversaturated neon colors, no extra fingers, no cropped head."
)

PROP_LAYOUT = (
    "Layout: vertical 3:4 museum catalog plate of a single object. The sword is shown whole from pommel to tip, laid "
    "diagonally from the upper left to the lower right on dark charcoal velvet, with generous empty space around it. "
    "Raking side light from the upper left, soft shadow on the velvet, a faint warm glow from the runes."
)

# ── bestiary：怪物圖鑑，木刻版畫 ─────────────────────────────────────────
BESTIARY_STYLE = (
    "Hand-carved woodcut and linocut relief print from an old naturalist's bestiary. Bold black ink, carved gouge lines "
    "that follow the forms, dense cross-hatching, large flat areas of solid black, crisp white cut-away highlights. "
    "Printed in black ink plus exactly ONE accent color, given below, used sparingly as a second printed color block that "
    "is slightly misregistered. Uneven ink density, visible wood grain in the black areas, aged off-white rag paper with "
    "fibers and faint foxing."
)
BESTIARY_LAYOUT = (
    "Layout: vertical 4:5 specimen plate. One subject, full body, centered, filling about 70 percent of the height, with "
    "wide empty paper margins on all sides. A small ground patch or prop under it, carved in the same style; no full "
    "background scene. No border, no frame, no caption box (the web page adds them)."
)
BESTIARY_HUMANOID = (
    "Although carved as a woodcut, this is a person, not a monster: realistic adult proportions, an expressive, "
    "readable face with a clear expression, carefully carved hands."
)
BESTIARY_AVOID = (
    "The image contains no text, no letters, no numbers, no runes that look like writing, no signature, no watermark and "
    "no logo. Not a painting, no photographic shading, no gradients, no full-color image, no second accent color, "
    "no anime style, no extra limbs."
)

CAST_B = {
    # ---- mascot ----
    "pocket-dm": dict(
        name="Pocket DM（說書人）", line="mascot", out="weeks/w12/img/char-pocket-dm.webp",
        char=CHARACTERS["pocket_dm"] + " The ivory robe falls to a long layered skirt with gold-embroidered hem, and she "
                                         "wears soft midnight-blue ankle boots.",
        palette="Palette: midnight blue, star gold, parchment white, ink black, faint cyan accents.",
    ),
    # ---- portrait ----
    "aiden": dict(
        name="艾登・瓦倫（主角騎士）", line="portrait", out="weeks/w12/img/char-aiden.webp",
        char=("Aiden Varen, a young human fighter in his mid twenties, lean and youthful: short dark brown hair with "
              "shaved sides, light stubble, amber eyes, a clearly visible thin pale scar cutting vertically through his "
              "left eyebrow, a determined, straightforward look of someone who would rather kick the door open than haggle. "
              "Slate-steel plate armor with dark brown leather joints; in the center of the breastplate a raised gold "
              "emblem shaped like a twenty-sided die, its faces blank and smooth. A short crimson half-cape covers ONLY his "
              "left shoulder, which is on the right side of the image; his right shoulder, on the left side of the image, "
              "shows bare steel with no cape. A longsword in his right hand, a round crimson shield with gold trim and the "
              "same blank gold twenty-sided-die emblem on his left arm. Articulated steel greaves and worn brown leather boots."),
        setting="Setting: the warm common room of a frontier inn at dusk, a hearth fire glowing behind him out of focus.",
        palette="Palette: steel grey, arcane crimson, legendary gold, dark leather brown, hearth amber.",
    ),
    "toblen": dict(
        name="托布倫・石丘（旅店老闆）", line="portrait", out="cast/img/toblen.webp",
        char=("Toblen Stonehill, a friendly human innkeeper in his late thirties, short and stocky: short brown hair, a "
              "short neat brown beard, kind tired eyes and an easy welcoming smile, the face of the best-informed man in "
              "town. A rough linen shirt with sleeves rolled up to the elbows, a brown wool vest, a clean white apron with a "
              "drying cloth tucked in its string, dark brown trousers and scuffed leather shoes. He stands beside the wooden bar, "
              "polishing a pewter tankard."),
        setting="Setting: behind the bar of the Stonehill Inn, shelves of bottles and hanging tankards, candlelight.",
        palette="Palette: warm oak brown, apron white, pewter grey, candle amber, a small touch of moss green.",
    ),
    "sildar": dict(
        name="席達・霍溫特（護衛騎士）", line="portrait", out="cast/img/sildar.webp",
        char=("Sildar Hallwinter, a veteran human warrior in his fifties, upright and honorable even when beaten: short "
              "grey-white hair, a short grey beard, a weathered face with a fresh bruise on the cheekbone and a cut lip, "
              "steady grey eyes. A faded, torn crimson tabard over dented chain mail, rope burns on his wrists, a bandage "
              "around one forearm, mud-stained trousers and worn leather boots. He stands straight, rubbing a sore wrist, recently "
              "freed from captivity."),
        setting="Setting: the mouth of a dark goblin cave, cold daylight behind him and smoke in the air.",
        palette="Palette: faded crimson, chain-mail steel, ash grey, cold daylight blue, dried-blood brown.",
    ),
    "gundren": dict(
        name="剛德倫・岩尋（矮人委託人）", line="portrait", out="cast/img/gundren.webp",
        char=("Gundren Rockseeker, an excitable, ambitious dwarf merchant and prospector: broad and short, a long "
              "red-brown beard in two thick braids bound with iron rings, bushy eyebrows, a ruddy nose, bright eager eyes "
              "and a grin as if he knows a secret worth a fortune. A battered leather miner's cap, a sturdy brown leather "
              "coat over a quilted vest, a rolled map tube on his belt, heavy iron-capped boots; short, broad dwarf proportions. "
              "He holds a folded map close to his chest with one thick hand."),
        setting="Setting: lantern light in a rough stone mine tunnel with glints of ore in the rock.",
        palette="Palette: rust red-brown, worn leather, lantern gold, stone grey, a little copper green.",
    ),
    "rune-sword": dict(
        name="凡戴爾符文長劍（道具）", line="prop", out="cast/img/rune-sword.webp",
        char=("The Phandelver rune longsword, an original prop: an elegant straight longsword of pale steel with a "
              "dark-iron cross guard shaped like a stylized mountain, a grip wrapped in dark red leather and a pommel set "
              "with a small polished garnet. Along the fuller three small engraved emblems glow faintly gold, spaced apart: "
              "a hammer over an anvil (dwarven craft), a tiny interlocking gear (gnomish ingenuity) and an eight-pointed "
              "star (human spellcraft). They are simple emblems, not letters. Fine forging marks along the edge."),
        palette="Palette: pale steel, dark iron, rune gold, garnet red, charcoal velvet.",
    ),
    # ---- bestiary ----
    "goblin": dict(
        name="克拉格莫哥布林", line="bestiary", out="cast/img/goblin.webp", accent="sulfur yellow",
        char=("A Cragmaw goblin ambusher, small and wiry, crouching low and ready to spring: long pointed ears, a flat "
              "nose, a wide mouth of small sharp teeth, glowing eyes. Ragged hide armor, a curved scimitar in one hand, a "
              "short bow and a quiver of black-feathered arrows on its back. A tripwire stretched across a stone at its "
              "feet."),
        accent_use="The accent color is used only for the glowing eyes and a few sparks of firelight.",
    ),
    "klarg": dict(
        name="熊地精首領・克拉格", line="bestiary", out="cast/img/klarg.webp", accent="rust orange",
        char=("Klarg, a bugbear chieftain: a huge, hairy, hunched humanoid with a short bear-like snout, small cruel eyes, "
              "long arms hanging down to his knees, a rusty spiked morningstar resting on his shoulder. He sits sprawled on "
              "a throne of stolen supply crates with a bearskin over the back, smug and boastful, plunder piled at his "
              "feet."),
        accent_use="The accent color is used only for the rust on the morningstar and the stolen goods.",
    ),
    "ripper": dict(
        name="狼・撕裂者", line="bestiary", out="cast/img/ripper.webp", accent="pale amber",
        char=("Ripper, a lean grey wolf with long shaggy fur, lunging forward out of shadow, ears back and teeth bared, "
              "on a nest of straw littered with gnawed bones."),
        accent_use="The accent color is used only for the eyes and a few bones.",
    ),
    "glasstaff": dict(
        name="玻璃杖（伊爾諾）", line="bestiary", out="cast/img/glasstaff.webp", accent="glass cyan", humanoid=True,
        char=("Glasstaff, a traitorous human wizard in his forties: a neatly trimmed dark beard, a high forehead, a "
              "nervous, arrogant sneer, darting eyes. A long wizard's robe with a high collar, a crimson-hooded cloak of "
              "his street gang thrown over one shoulder, and a tall staff made of clear glass that he grips with both "
              "hands. A small rat scurries at his feet."),
        accent_use="The accent color is used only for the glass staff and its faint glow.",
    ),
    "king-grol": dict(
        name="葛洛王", line="bestiary", out="cast/img/king-grol.webp", accent="tarnished bronze",
        char=("King Grol, an old bugbear king: massive and grizzled, his fur greying, one torn ear, heavy scars across "
              "his snout, a crude crown of hammered metal. He leans on a huge spiked morningstar, a wolf crouched beside "
              "him, a ruined castle stair under his feet."),
        accent_use="The accent color is used only for the crude crown and the morningstar head.",
    ),
    "hamun": dict(
        name="哈曼・寇斯特", line="bestiary", out="cast/img/hamun.webp", accent="blood red", humanoid=True,
        char=("Hamun Kost, a human necromancer from a distant land of red-robed wizards: shaved head covered in intricate "
              "tattoos, a cold calculating stare, thin lips. Flowing red robes with layered sleeves, one hand raised and "
              "trailing faint wisps of necromantic smoke, an old tomb stone and a rising skeletal hand beside him."),
        accent_use="The accent color is used only for the robes.",
    ),
    "venomfang-true": dict(
        name="毒牙（綠龍真身）", line="bestiary", out="cast/img/venomfang-true.webp", accent="emerald green",
        char=("Venomfang, a young green dragon in its true form, coiled on the broken top of a ruined wizard's tower: "
              "a long serpentine neck, a tall wavy crest running from its brow down its spine, leathery wings half "
              "spread, a whip-like tail, cunning narrow eyes, poison mist drifting from its jaws. A small hoard of coins "
              "and an axe handle among the rubble."),
        accent_use="The accent color is used only for the poison mist and the dragon's eyes and crest.",
    ),
    "black-spider": dict(
        name="黑蜘蛛（納茲納）", line="bestiary", out="cast/img/black-spider.webp", accent="violet", humanoid=True,
        char=("Nezznar the Black Spider, a drow wizard: an elf with dark grey skin and long white hair, sharp pointed "
              "ears, narrow calculating eyes and a thin smile. An elegant dark robe embroidered with web patterns, a staff "
              "topped with a carved spider, a giant spider crouched on the cave wall behind him."),
        accent_use="The accent color is used only for faint magical light on the staff and the spider's eyes.",
    ),
}


def positive(key):
    c = CAST_B[key]
    if c["line"] == "mascot":
        parts = [MASCOT_STYLE, MASCOT_LAYOUT, "Character: " + c["char"], MASCOT_RENDER, c["palette"],
                 "The image contains no text, no letters, no numbers (every die face is blank), no signature, no watermark "
                 "and no logo. No angel halo ring above the head. No 3D plastic render, no extra fingers."]
    elif c["line"] == "portrait":
        parts = [PORTRAIT_STYLE, PORTRAIT_LAYOUT, "Character: " + c["char"], c["setting"], c["palette"], PORTRAIT_AVOID]
    elif c["line"] == "prop":
        parts = [PORTRAIT_STYLE.replace("character portrait, like a hand-painted character-select illustration",
                                        "prop illustration, like a hand-painted item plate"),
                 PROP_LAYOUT, "Object: " + c["char"], c["palette"], PORTRAIT_AVOID.replace(", no cropped head", "")]
    else:
        parts = [BESTIARY_STYLE, BESTIARY_LAYOUT, "Subject: " + c["char"]]
        if c.get("humanoid"):
            parts.append(BESTIARY_HUMANOID)
        parts += [f"Accent color: {c['accent']}. {c['accent_use']} Everything else is black ink on the paper.",
                  BESTIARY_AVOID]
    return "\n\n".join(parts)


WORKFLOW_OF = {"mascot": "mascot", "portrait": "portrait", "prop": "portrait", "bestiary": "bestiary"}

if __name__ == "__main__":
    md = ["# 《失落的凡戴爾礦坑》B 組提示詞（Krea 2）\n",
          "整段貼到對應工作流的「正向提示詞」。工作流設定與重現步驟見 ../README.md；美術線規劃見 ../design/角色陣容.md。",
          "先試：艾登（portrait）、哥布林（bestiary），風格確定後再整批出。\n",
          "| 鍵 | 角色 | 工作流 | 存成 |", "|---|---|---|---|"]
    md += [f"| {k} | {c['name']} | {WORKFLOW_OF[c['line']]} | `{c['out']}` |" for k, c in CAST_B.items()]
    md.append("")
    for k, c in CAST_B.items():
        md.append(f"## {k}　{c['name']}（工作流 {WORKFLOW_OF[c['line']]}）\n\n```\n{positive(k)}\n```\n")
    Path(__file__).with_name("prompts_cast_b.md").write_text("\n".join(md), encoding="utf-8")
    print("ok", len(CAST_B))
