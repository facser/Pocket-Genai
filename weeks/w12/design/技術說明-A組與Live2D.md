# 《d20 法典》A 組角色：設定、提示詞與 Live2D 技術說明

> 2026-12-11 的交付文件，收進倉庫當技術紀錄。文中的 `psd/`、`tools/`、`DND角色設計/` 是交付包與本機原始檔的資料夾；倉庫裡對應的位置：綁定 PSD 在 `live2d/engine/models/`，腳本在 `weeks/w12/workflow/`，總覽見 [`../README.md`](../README.md)。

> 給接手整合的分支看的交付文件（2026-12-11 整理）。
> 內容：角色發想與設定、配色、每位角色的提示詞、圖像生成配方、Live2D 拆層與綁定的技術細節、整合方式與已知問題。
> 題材：D&D 5e《失落的凡戴爾礦坑》（Lost Mine of Phandelver）。非官方同人作品，依 Wizards of the Coast Fan Content Policy 非商業使用；規則名詞取自 SRD 5.1（CC-BY-4.0）。

---

## 0. 交付內容

```
Live2D角色交付/
├─ 技術說明.md            ← 本文件
├─ psd/                   ← 最終可用的綁定 PSD（拖進 engine 就會動）
│   ├─ <key>.psd
│   └─ <key>.json         ← 放回原海報用的位置與比例、閉眼資料、圖層清單
├─ engine/                ← 我們改過的 Anime2.5DRig（MIT，見 engine/LICENSE、engine/NOTICE-d20修改.md）
└─ tools/
    ├─ build_rig_psd.py   ← See-Through PSD → 綁定 PSD（合併、修正、產生閉眼）
    └─ build_all.sh       ← 六個角色的實際參數（在 DND角色設計/live2d/ 執行，原始 PSD 在 ../PSD版）
```

| key（與作品集 cast.html 一致） | 角色 | 綁定 PSD | 畫布 | 對應原圖（`DND角色設計/`） |
|---|---|---|---|---|
| `garaele` | c01 嘉蕾兒修女 | `psd/garaele.psd` | 1280×794 | `嘉蕾兒修女1.png`（2560×1072） |
| `agatha` | c02 阿嘉莎 | `psd/agatha.psd` | 1813×1069 | `阿嘉莎.png`（3840×1603） |
| `halia` | c03 哈莉亞・桑頓 | `psd/halia.psd` | 1803×1069 | `哈莉亞.png` |
| `venomfang` | c04 毒牙（擬人） | `psd/venomfang.psd` | 1280×777 | `毒牙（綠龍擬人）.png` |
| `tymora` | c05 幸運女神（擬人） | `psd/tymora.psd` | 1760×1069 | `幸運女神擬人.png` |
| `forge` | c06 法術熔爐（擬人） | `psd/forge.psd` | 1600×1069 | `法術熔爐擬人.png` |

原始資料位置（未複製進本資料夾）：
- 設定規劃：[`角色設定規劃-A組.md`](角色設定規劃-A組.md)、[`角色陣容.md`](角色陣容.md)
- 提示詞產生器：`../prompts/prompts_cast.py`（輸出 `prompts_cast.md`）、共用區塊 `../prompts/prompts_krea2.py`
- Krea 2 工作流：`../workflow/build_workflow_krea2.py`；模型與 LoRA 清單見 [`../README.md`](../README.md)
- See-Through 原始拆層 PSD：`DND角色設計/PSD版/`
- 開發中的工作資料夾：`DND角色設計/live2d/`（含 `Live2D流程.md`、`crops.json`）

---

## 1. 角色發想

### 1.1 系列概念
「冒險人物誌」：每位角色是一張 21:9 的展覽級編輯海報，**角色 × 一條 SRD 規則**。左半邊是發光的規則圖解，右半邊是角色，背後是 d20 二十面體的神聖幾何。七張（含封面 Pocket DM）依冒險章節排列。

| 章節 | 舞台 | 本組角色 |
|---|---|---|
| 第二章 凡達林 | 礦業小鎮 | 嘉蕾兒修女（幸運神殿）、哈莉亞（礦工交易所） |
| 第三章 蜘蛛網 | 荒野 | 毒牙（桑德樹廢墟）、阿嘉莎（康尼貝里） |
| 第四章 迴音洞窟 | 失落礦坑 | 法術熔爐（終點） |
| 貫穿全篇 | — | 幸運女神（嘉蕾兒的信仰） |

關係線：幸運女神 →（信仰）嘉蕾兒 →（委託冒險者去問）阿嘉莎；凡達林的兩股勢力：哈莉亞（暗中想掌控小鎮）與毒牙（荒野的威脅）；所有人追逐的寶藏是法術熔爐；Pocket DM 是說書人。

### 1.2 系列共通原則
1. **一眼辨識點**：每人一個剪影級特徵，縮到拇指大小也認得出來。
2. **一人一主色**：並排時顏色不撞。
3. **一人一條 SRD 規則**，且與她的故事有關。
4. **三種性格溫度**：明亮（嘉蕾兒、幸運女神）、危險（毒牙、哈莉亞）、冷寂（阿嘉莎、熔爐）。
5. **貼合官方設定、造型原創**：種族、陣營、性格、關鍵道具照官方（Forgotten Realms Wiki 查證，來源見第 7 節）；臉、服裝、配色是我們的設計。官方沒寫的細節（例如哈莉亞的年紀、單片眼鏡）屬於我們的詮釋。

### 1.3 逐一設定

#### c01 嘉蕾兒修女 Sister Garaele｜熱血的傳教者，暗中的情報員
- **官方**：精靈女性，5 級牧師，混亂善良。幸運女神的年輕侍祭，看顧凡達林的幸運神殿；狂熱又話多，鎮上倒楣時會責備居民信仰不夠，但人緣好。痛恨紅印幫、身上帶很多治療藥水。秘密身分是豎琴手（Harpers）成員；奉命去找女妖阿嘉莎打聽法術書下落，疲憊帶傷地回來。
- **我們的詮釋**：表情從「溫柔微笑」改成「正在說服你」的熱切神情。
- **一眼辨識點**：硬幣聖徽、左前臂繃帶、腰間一排治療藥水、領口的豎琴與新月別針（偽裝成普通飾品）。
- **造型**：淡金色編辮長髮、精靈尖耳、銀綠眼；白銀祭司袍配天藍內襯、硬幣紋刺繡；硬幣頂的短杖、經書。
- **規則**：祝福術（Bless）——掌心升起三顆發光 d4，以光線連向大 d20。

#### c02 阿嘉莎 Agatha the Banshee｜冬風之女，收藏法術書的女妖
- **官方**：精靈女妖，「無冬森林的幽魂」，住在康尼貝里附近。外貌是穿飄逸長禮服的精靈少女，眼睛蒼白無神卻看見一切。生前是強大法師，蒐集法術書與魔法物品當交易籌碼，容易被奉承、愛收禮物。名字可能意為「冬風」。
- **我們的詮釋**：保持美麗的臉，只讓指尖像枯枝般乾裂（暗示已死）；身邊漂浮法術書；霜藍、冰晶、雪花的冬風意象；髮間插著嘉蕾兒要送的鑲寶石銀梳（交易已成立）。
- **一眼辨識點**：下半身化為霧氣、沒有瞳孔的乳白眼、漂浮的法術書。
- **規則**：女妖的哀號與體質豁免——幽光音波掃過戰棋地圖，中心的 d20 出現裂痕。

#### c03 哈莉亞・桑頓 Halia Thornton｜耐心等著收網的人
- **官方**：人類女性，凡達林礦工交易所會長，黑網（Zhentarim）特務。強悍、有耐心、得罪她很危險；紅印幫唯獨不碰她。她懸賞紅印幫首領，想讓冒險者替她除掉首領、自己接手幫派。
- **我們的詮釋**：二十多歲（官方未寫）、單片眼鏡（我們的設計）；帳本裡夾著紅蠟封的懸賞令；手臂搭著紅印幫的紅斗篷（暗示收編）；「耐心的危險」——不急不徐、早就算好的從容。系列中唯一不施法的角色：不用魔法光效，用燭光與金幣反光。
- **一眼辨識點**：單片眼鏡、帳本、懸賞令、喉間的有翼黑蛇胸針（黑網標誌）。
- **規則**：對抗檢定（欺瞞 vs 洞察）——兩顆 d20（酒紅、金）隔著發光天秤線對峙。

#### c04 毒牙（擬人）Venomfang｜撕開塔頂的掠食者
- **官方**：年輕綠龍（官方未指定性別，擬人成少女不違背設定）。撕開桑德樹廢墟法師塔的塔頂住進去，護財、怕死（重傷就逃）。綠龍特徵：從鼻尖沿背脊延伸的波浪鰭冠、分岔舌、沒有外耳、斑駁鱗片越近爪越淡、吐有毒氯氣；狡猾愛說謊，獵殺時故意留活口審問。
- **我們的詮釋**：頭部以鰭冠為主角（不是一般龍角）、鰭狀耳翼、笑時露出分岔舌尖、小翅膀像披風收在背後、尾巴纏著塔樓殘磚、背景是破塔頂剪影、寶物堆露出附魔斧柄（彩蛋）。
- **一眼辨識點**：額頭延伸到背脊的翡翠鰭冠、分岔舌、尾巴與殘磚。
- **規則**：毒息（錐形範圍＋體質豁免）——綠色毒霧在方格上蓋出三角形錐形範圍。

#### c05 幸運女神（擬人）Lady Luck / Tymora｜鑽石骰子的女主人
- **官方**：善神，「微笑的女士」「閃耀鑽石骰子的女主人」。與厄運女神貝沙芭是雙胞胎。近期形象：健美、俏皮小鼻子、飄逸白色長髮、額前一撮跳動的頑皮髮絲、赤腳、藍色鑲銀邊長袍；偏好藍與銀；顯現象徵是銀色的鳥與光芒；最愛拿硬幣當飛鏢。性格開朗、好奇、愛惡作劇、不記仇。
- **我們的詮釋**：白銀長髮＋額前翹起的髮絲、赤腳、樸素細金冠、手上停著銀色小鳥、背後的硬幣光環「正在被彈射出去」、單眼眨眼的笑容。與嘉蕾兒同為銀藍色系（刻意呼應信仰），以髮色與髮型區分（嘉蕾兒淡金編辮；女神白銀散髮）。
- **一眼辨識點**：硬幣光環、額前翹髮、赤腳、銀色小鳥。
- **規則**：激勵與大成功——彈出的硬幣擊中金色 d20，炸出星芒（骰出 20）。
- **延伸（選做）**：雙胞胎貝沙芭做同構圖、反轉配色的「大失敗」海報。

#### c06 法術熔爐（擬人）Forge of Spells｜火盆裡的最後一點綠焰
- **官方**：迴音洞窟裡的魔法鍛造間，中央台座的綠焰火盆是魔力來源。約九百年前由矮人、地底侏儒工匠與人類法師共同打造（凡戴爾盟約），原本能永久附魔；獸人攻陷礦坑後牆面燒黑、工作檯毀壞，魔力衰退到只能暫時附魔。守護者是一隻發了瘋的單眼凝視者。
- **我們的詮釋**：沉靜、寂寞、衰微——輝煌過、如今只剩殘火。頭髮是綠色靈火、末端稀薄快熄滅；燒焦有裂痕的青銅護甲；雙手捧著綠焰火盆（比鍛造鎚更準確）；肩後躲著一隻小小、可愛的單眼守護者。
- **一眼辨識點**：綠焰頭髮、綠焰火盆、燒焦的護甲。
- **規則**：魔法武器術（Magic Weapon）／+1 武器——綠焰注入一把普通長劍，劍身浮現符文光環（不寫數字）。

---

## 2. 配色

### 2.1 系列共通
| 用途 | 顏色 |
|---|---|
| 外框 | 溫暖象牙色羊皮紙、淡金箔壓紋、右下暗紅蠟封（無字） |
| 中央面板 | 深墨藍（ink navy）戰棋地圖，細方格，傾斜約 5° |
| 神聖幾何 | 超細象牙金線的二十面體＋細圓與 20 個刻度 |
| 作品集網頁 | 沿用遊戲的 Tailwind 色：slate-950（底）、amber（強調）、rose（警示／重點） |

### 2.2 每位角色
「卡片主色」是作品集 `cast.html` 角色卡使用的 CSS 色（`--c`），「提示詞色票」是生成時寫進提示詞的 Palette。

| 角色 | 主色概念 | 卡片主色 | 提示詞色票 | 性格溫度 |
|---|---|---|---|---|
| 嘉蕾兒修女 | 月光銀＋天藍 | `#3b6ea8` | moonlit silver, pale gold, sky blue, ivory white, ink black, potion red（點綴） | 明亮 |
| 阿嘉莎 | 幽魂白＋霜藍 | `#4f7896` | ghost white, frost blue, pale teal, violet grey, ink black, tarnished silver（冷色，金只用在二十面體） | 冷寂 |
| 哈莉亞 | 酒紅＋金 | `#8f2236` | burgundy, ink black, gold, ivory, candlelight amber, crimson（少量） | 危險 |
| 毒牙 | 翡翠綠＋黑 | `#1f7a5c` | emerald, jade, ink black, gold, pale mint | 危險 |
| 幸運女神 | 銀＋藍（官方偏好色） | `#3d64b8` | silver, sky blue, deep blue, white, a little gold, ink black | 明亮 |
| 法術熔爐 | 幽綠火焰＋青銅 | `#2c8f86` | spectral green, bronze, ink black, ember orange, white | 冷寂 |

---

## 3. 提示詞

每位角色的完整正向提示詞＝**共通區塊 A（風格）＋ B（版面）＋ 角色描述 ＋ 規則圖解 ＋ C（渲染）＋ 色票 ＋ D（禁止事項）**。
共通區塊只列一次；各角色只列不同的部分。完整拼好的版本（可直接貼進 ComfyUI）在 [`../prompts/prompts_cast.md`](../prompts/prompts_cast.md)。底圖：哈莉亞用 `k2_plate_02.png`，其餘用 `k2_plate_01.png`。

### 3.1 共通區塊

**A 風格**
```
Exhibition-grade fantasy editorial poster, a limited-edition art print from a museum show. Refined anime-style illustration with delicate fine line art, combined with an ink-drawn tabletop battle map and glowing d20 sacred geometry. Mixed media: soft watercolor washes, dry-brush ink, touches of gold leaf, visible cotton paper grain.
```

**B 版面**
```
Layout: an aged warm-ivory parchment border frames the whole image, with visible fibers and faint gold-foil embossing, and a small dark red wax seal without lettering in the lower right corner. Across the middle lies a large deep ink-navy battle-map panel, tilted about five degrees, with torn dry-brush edges and an ultra-fine faint square grid. Behind the character's head floats a huge wireframe icosahedron, the shape of a twenty-sided die, drawn in ultra-thin ivory-gold lines inside a thin circle with twenty tiny tick marks, glowing softly. The character stands center-right, facing the viewer, large in the frame; her hair and clothing break out of the dark panel and overlap the parchment border, creating depth. The left half of the panel holds the rule diagram described below, glowing, with empty dark space around it. On the right, small floating cards: a dark circular card with fine concentric rings in the upper right, and a blank parchment card with a smaller line-art sketch card overlapping it in the lower right.
```

**C 渲染**
```
Rendering: luminous gem-like eyes with layered highlights, backlit hair strands with soft rim light, translucent glowing fabric, intricate gold embroidery, clean line-art armor and ornaments with minimal highlights. Key light comes from the glowing rule diagram on the left, rim light from the icosahedron behind. High contrast between the bright parchment, the dark navy panel and the glowing gold lines.
```

**D 禁止事項**
```
The image contains no text, no letters, no numbers (every die face is blank), no formulas, no signature, no watermark and no logo. No angel halo ring above the head. No 3D plastic render, no muddy grey-green tones, no orange or peach color cast, no neon colors, no extra fingers.
```

### 3.2 各角色

完整提示詞只保留一份，在 [`prompts_cast.md`](../prompts/prompts_cast.md)（由同資料夾的 `.py` 產生）。

## 4. 圖像生成技術（Krea 2，ComfyUI）

配方照搬參考作品（otis222 千禧年系列）公開的做法，再加上我們的版面底圖。

| 項目 | 設定 |
|---|---|
| 主機 | 實驗室 Linux「DQI」，RTX 4090 24 GB（與論文服務共用），ComfyUI |
| 底模 | `krea2_turbo_fp8_scaled.safetensors`（Comfy-Org/Krea-2） |
| 文字編碼器 | `qwen3vl_4b_fp8_scaled.safetensors`（CLIPLoader，type `krea2`） |
| VAE | `qwen_image_vae.safetensors` |
| LoRA（LoraLoaderModelOnly 串接） | krea2-masterpieces-v51 **1.0**、si_(wooupp) **0.60**、z3zz4-k2-5 **0.35**、houtei9_style **0.25**、Detailer-KREA2 **0.50**（皆來自 Civitai） |
| CFG | 1.0，反向條件用 ConditioningZeroOut 歸零（只用正向提示詞） |
| 起點 | 版面底圖 `k2_plate_0X.png`（2560×1072，21:9）VAE Encode 後做 img2img |
| ① 一採 | KSampler ER-SDE / simple，12 步，denoise **0.88**，seed randomize（抽卡用） |
| ② 二採 | ImageScaleBy ×1.25（nearest-exact）→ Euler / simple，8 步，denoise **0.35** |
| ③ 三採 | Euler / simple，6 步，denoise **0.15** |
| 輸出 | ImageScaleToMaxDimension（lanczos）長邊 3840 → 3840×1603 |
| 固定 seed | 20261211（挑到好的構圖後改 fixed 細修） |

已知問題：
- 模型會在規則圖下方寫出假的說明文字、在骰子上畫數字（提示詞已禁止但仍會出現）→ 之後用 HTML 排版蓋掉。
- 3840 版有色塊（posterize）感；2560 的 `嘉蕾兒修女1.png` 乾淨。懷疑是二採的 nearest-exact 放大，可改 lanczos（未驗證）。

---

## 5. Live2D 技術細節

### 5.1 整體流程

```
21:9 海報（3840×1603）
   │ ① ComfyUI：ImageCrop 裁切角色 → See-Through 拆層（resolution 1280）→ Download PSD
   │    每個角色跑兩次：近景（頭到腰，臉夠大）＋寬景（含整隻手、斗篷、翅膀、髮尾）
   ▼
原始 PSD（DND角色設計/PSD版/，1280×1280，約 19～23 層，圖層名如 eyewhite-l）
   │ ② tools/build_rig_psd.py：換回原圖座標 → 合併近景臉部＋寬景身體 → 修正 → 產生閉眼
   ▼
綁定 PSD（psd/<key>.psd）＋ 位置資料（psd/<key>.json）
   │ ③ engine/（改過的 Anime2.5DRig）：自動綁定、眨眼、轉頭、頭髮物理、呼吸
   ▼
網頁上的 2.5D 動態角色（WebGL）
```

這不是 Live2D Cubism 的 .moc3 模型，而是「Live2D 風格」的網頁 2.5D 動態（與參考作品相同路線）。

### 5.2 使用的工具與授權

| 工具 | 用途 | 授權 | 備註 |
|---|---|---|---|
| [See-Through](https://github.com/shitagaki-lab/see-through)（SIGGRAPH 2026） | 單張動漫圖 → 最多 23 層語意分層 PSD | Apache-2.0 | 模型：LayerDiff 3D（`layerdifforg/seethroughv0.0.2_layerdiff3d`，約 10 GB）＋ Marigold 深度 |
| [ComfyUI-See-through](https://github.com/jtydhr88/ComfyUI-See-through) | See-Through 的 ComfyUI 節點 | 未標授權 | 只在 DQI 上使用，**不重新散布它的程式碼** |
| [Anime2.5DRig](https://github.com/852wa/Anime2.5DRig)（commit `7ddbd99`） | PSD 自動綁定與 WebGL 動態 | MIT | 我們的修改版在 `engine/`，保留 LICENSE，修改見 `engine/NOTICE-d20修改.md` |
| psd-tools、numpy、scipy、Pillow | 合併與產生閉眼 | MIT／BSD | `pip install psd-tools scipy` |

參考作品本身的程式碼沒有授權聲明，**我們沒有複製**，只參考它公開說明的流程。

### 5.3 See-Through 拆層設定（DQI）
- 工作流：以外掛附的 `seethrough-basic.json` 為底，在 LoadImage 與 GenerateLayers 之間插入 **ImageCrop**（標題「裁切角色」），GenerateLayers 的 resolution 由 1024 改為 **1280**。存成 `user/default/workflows/seethrough-crop1280.json`。
- 為什麼要裁切：See-Through 會把輸入**置中補成正方形**再縮到 resolution。整張 21:9 海報直接丟，臉只剩約 78 px、眼睛 13 px，無法綁定。
- 為什麼要兩次：近景臉大但會切到手（「斷手」）；寬景身體完整但臉太小。由合併腳本各取所長。
- 顯示記憶體：bf16、1280 約需 12～16 GB，不要和 Krea 2 同時跑。
- 實際使用的裁切（x, y, 寬, 高；以原圖像素計）——**以原圖比對確認過**，部分和 `crops.json` 的建議值不同：

| 角色 | 近景 | 寬景 | 最終採用 |
|---|---|---|---|
| 阿嘉莎 | 900, 0, 1920, 1603 | 600, 0, 2720, 1603 | 近景臉＋寬景身體，並隱藏 `ears-r` |
| 嘉蕾兒修女 | （跑在 `嘉蕾兒修女2.png` 上，與寬景不同圖，不用） | 384, 0, 1728, 1072（`嘉蕾兒修女1.png`） | 只用寬景（臉約 190 px，夠用） |
| 幸運女神 | 900, 0, 1920, 1603 | 832, 0, 2640, 1603 | 近景臉＋寬景身體；眼白、頭飾從寬景補 |
| 哈莉亞 | 900, 0, 1920, 1603 | 672, 0, 2704, 1603 | 近景臉＋寬景身體 |
| 毒牙 | （近景檔案其實是寬景的重複，缺） | 896, 0, 2640, 1603 | 只用寬景（臉約 155 px） |
| 法術熔爐 | 1150, 0, 1920, 1603 | 912, 0, 2400, 1603 | 近景臉＋寬景身體；眼白移到虹膜下 |

裁切值的檢查方法：把 PSD 合成圖和原圖依假設的裁切重新取樣後比較平均誤差（正確約 10～25，錯誤 55 以上），並以 40 px→8 px 兩段網格搜尋找出實際值。

### 5.4 `build_rig_psd.py` 做了什麼

1. **換回原圖座標**：See-Through 畫布邊長 `S`（1280）、裁切 `(x, y, w, h)`，`side = max(w, h)`、比例 `s = S / side`、補邊 `padx = (side − w)/2`、`pady = (side − h)/2`。圖層在畫布的左上 `(L, T)` 對應原圖座標 `(L/s − padx + x, T/s − pady + y)`。
2. **合併**：以寬景的圖層順序為主；寬景的臉部圖層（face、facedetail、nose、mouth、eyewhite、irides、eyelash、eyebrow、ears、earwear、headwear、eyewear、front hair）整組換成近景的，放在寬景 `face` 原本的位置。近景缺的臉部圖層從寬景補，插在寬景裡它後面第一個近景也有的圖層之前。
3. **輸出畫布**：範圍＝寬景的裁切區，比例＝近景的比例（臉保持近景解析度，身體由寬景放大約 1.4 倍）。驗證：近景和自己合併時與原 PSD 逐像素相同；用模擬的寬景合併，各層位置誤差在 1 px 內。
4. **修正 See-Through 的問題**：
   - `--hide`：隱藏憑空補畫的圖層（阿嘉莎的 `ears-r` 是一隻蓋在左眼角上的假尖耳，造成臉上白色色塊）。
   - 兩次拆層都有的身體圖層，前後順序照近景排：阿嘉莎的寬景把右手臂（`handwear-l`）排在最底層，上臂被後髮蓋住，手看起來和身體分開；近景的順序是對的（手臂在後髮之上）。
   - 略過面積小於 64 px 的空圖層（例如 1×1 的 `handwear-r`）。
   - 眼白排在虹膜上面時移到下面（法術熔爐右眼原本一片白）。
   - 去掉 `-l`／`-r` 後綴：Anime2.5DRig 不認得後綴，會當成未知圖層而不眨眼；它自己依臉的中線分左右。
   - `mouth` 改名 `mouth_close`：Anime2.5DRig 把 `mouth` 當成「張嘴」，靜止時會換成它內建的通用閉嘴，畫好的笑容會不見；改成靜止時的嘴就照原圖顯示。
5. **產生專屬閉眼圖層 `eye_close`**（插在最後一個眼睛圖層之上）：
   - 頭部傾斜角 `roll = atan2(右虹膜中心 y − 左虹膜中心 y, x 差)`，限制 ±0.6 rad。六人分別為：阿嘉莎 −26.0°、嘉蕾兒 −7.1°、幸運女神 13.6°、哈莉亞 −1.7°、毒牙 12.6°、熔爐 −10.8°。
   - **膚色補底**：眼睛範圍（眼白＋虹膜＋睫毛的聯集）向外擴約 6%，用周圍臉部膚色做高斯加權內插補平。
   - **閉眼線**：沿傾斜方向、位於眼睛高度 55% 處，中間往下彎（弧度＝眼長 12%），外眼角較粗（最粗＝眼長 10%，限 2～6 px）並帶一小撇往外上方；顏色取睫毛較暗的 40% 像素的中位數 × 0.85。
6. **輸出**：RGBA 模式的 PSD（RGB 模式會把透明度存成遮罩，Anime2.5DRig 讀不到）；另存 `<key>.json`。

用法：
```
python build_rig_psd.py --a 近景.psd --a-crop x,y,w,h [--b 寬景.psd --b-crop x,y,w,h] [--hide 圖層名 ...] --out 輸出.psd
```

### 5.5 `psd/<key>.json` 格式（放回海報用）
```json
{
 "source_region": [x, y, w, h],   // 綁定 PSD 畫布對應原海報的範圍（原圖像素）
 "scale": 0.6667,                 // 每 1 個原圖像素 = scale 個畫布像素
 "canvas": [W, H],
 "eye_close": {"roll_deg": -26.0, "eyes": [{"center": [x, y], "length": 36}, ...]},
 "layers": ["handwear（handwear-l）", ...]   // 輸出名（See-Through 原名）
}
```
把動態角色疊回海報：畫布左上角放在原圖 `(source_region.x, source_region.y)`，縮放 `1 / scale`（以 3840 寬的原圖為準；在網頁上依海報顯示寬度再等比換算）。嘉蕾兒的原圖是 2560 寬版。

### 5.6 `engine/` 的修改（Anime2.5DRig，程式中以 `[d20]` 標記）

| 檔案 | 修改 | 原因 |
|---|---|---|
| `lib/rigger.js` | 新增錨點 `eyeRoll`（左右虹膜連線角度，±0.6 rad）與 `closeX` | 閉眼方向要跟著頭部傾斜 |
| `lib/app.js` | 新增 `lidSquash()`：眼皮往閉眼線壓縮的方向改為垂直於傾斜線；傾斜 0 時與原版相同 | 原版一律往正下方壓，斜臉角色眨眼變形 |
| `lib/app.js` | 眨眼：間隔 2.8–6.2 秒（原 1.6–5.4）、連眨 10%（原 18%）、閉合 0.07 秒、停留 0.06 秒（原 0.34）、張開 0.14 秒 | 原版閉眼停太久，像打瞌睡 |
| `lib/app.js`、`index.html` | 「ランダム口パク」（隨機開合嘴巴）預設關閉 | 沒有張嘴圖層，開合只會拉扯嘴和下巴，看起來在閃 |
| `lib/app.js` | **安靜模式（預設）**：只眨眼，加上偶爾一陣微風吹動頭髮（約每 10～20 秒一陣、振幅為原版 6 成）；不轉頭、不做隨機動作、不跟隨滑鼠、不呼吸。網址加 `?calm=0` 回到原版動作 | 作品集裡的角色要安靜地「活著」，轉頭和跟隨滑鼠看起來很奇怪 |

另外從原版移除了 `sample.psd`、`sample2.psd`（首頁的範例按鈕會 404，不影響使用）。保留 `eye_close.psd`、`mouth_close.psd`（引擎載入的通用部件）。

### 5.7 驗證結果（2026-12-11，本機瀏覽器）
- 六個綁定 PSD 載入後診斷全部正常：face、eyewhite、irides、eyelash、eye_close、eyebrow、mouth_close、頭髮物理（前髮 5～6 束、後髮 5～6 束）。唯一的「✕ 開き口（mouth_open）」是預期的（不做嘴型）。
- 閉眼：半閉、全閉都沿頭部傾斜閉合（阿嘉莎 −26° 最明顯）。
- 安靜模式：連續 60 幀下巴與脖子 0 像素變化（頭和身體不動），頭髮區域每幀數十到數百像素的微小變化並隨陣風起伏。
- 嘴：口パク關閉時連續 8 幀嘴部 0 像素變化；畫好的嘴（嘉蕾兒、幸運女神張嘴笑）照原圖顯示。
- 阿嘉莎寬景合併後雙手完整；其他角色的手、斗篷、翅膀、尾巴、髮尾都在畫布內。

### 5.8 如何執行
```
cd engine
python -m http.server 8790
```
- 編輯模式：開 `http://localhost:8790/`，把 `psd/<key>.psd` 拖進去。可用「アンカー編集」微調臉、眼、嘴的基準點，「設定JSON」匯出調整。
- **只顯示角色（適合嵌入網頁）**：把 PSD 放進 engine 資料夾後開 `http://localhost:8790/?obs=1&model=<key>.psd`（可加 `&settings=<key>.rig.json` 套用調整）。已實測 `?obs=1&model=` 可直接載入並播放（只有角色、沒有編輯介面）；背景是否透明到 iframe 外層尚未測試。

---

## 7. 已知限制與待辦
- 沒有張嘴圖層，不做嘴型（若要說話動畫，需另外生成 `mouth_open`）。
- 毒牙只有寬景（臉約 155 px），眼睛細節較少；要更好可在 DQI 補跑近景 910, 0, 1920, 1603。
- 嘉蕾兒只用寬景；她的近景誤跑在第 2 張圖上。
- 角色身後的背景沒有補畫：疊回海報、角色轉頭或手臂擺動時，原海報上的角色會從邊緣露出。（2026-12-11 已處理：改用 `../workflow/make_bg.py` 以圖層聯集當遮罩、影像金字塔補色，輸出 `img/bg-<key>.webp`。）
- 閉眼圖層是程式畫的通用閉眼線，近看比手繪簡單；之後可改成 AI 生成的閉眼圖。
- （已完成）B 組見 [`技術說明-B組.md`](技術說明-B組.md)；海報文字改用 HTML 排字（`src/templates/posters.html`）。

## 8. 官方設定查證來源
- Forgotten Realms Wiki：[Garaele](https://forgottenrealms.fandom.com/wiki/Garaele)、[Agatha](https://forgottenrealms.fandom.com/wiki/Agatha)、[Halia Thornton](https://forgottenrealms.fandom.com/wiki/Halia_Thornton)、[Venomfang](https://forgottenrealms.fandom.com/wiki/Venomfang)、[Green dragon](https://forgottenrealms.fandom.com/wiki/Green_dragon)、[Tymora](https://forgottenrealms.fandom.com/wiki/Tymora)、[Forge of Spells](https://forgottenrealms.fandom.com/wiki/Forge_of_Spells)
- 規則：[SRD 5.1](https://dnd.wizards.com/resources/systems-reference-document)（CC-BY-4.0）——祝福術、女妖、年輕綠龍、魔法武器術、對抗檢定、激勵。
- 參考作品：[otis222 千禧年系列](https://otis222.github.io/millennium-style-series/)（只參考流程，不複製程式或圖）。
