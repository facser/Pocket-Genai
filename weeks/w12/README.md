# 第 12 週《d20 法典》：圖像怎麼生成的

這份文件交代第 12 週與「冒險人物誌」每一張 AI 生成圖的來源：用哪一段提示詞、哪個工作流、哪張底圖，以及後製步驟。
網頁上的說明在 [`index.html`](index.html)（原始碼 `src/pages/w12.html`）；這裡是重現用的技術細節。

## 資料夾

| 路徑 | 內容 |
|---|---|
| [`design/角色設定規劃-A組.md`](design/角色設定規劃-A組.md) | A 組六位角色的設計規劃：官方設定查證、主色、一眼辨識點、搭配的規則、AI 容易畫錯的地方 |
| [`design/角色陣容.md`](design/角色陣容.md) | 為什麼選《失落的凡戴爾礦坑》、使用規範、A 組與 B 組三條美術線的分工 |
| [`prompts/`](prompts/) | 提示詞產生器（`.py`）與產出的完整提示詞（`.md`，整段可直接貼進 ComfyUI） |
| [`prompts/archive/`](prompts/archive/) | 早期三輪（Gemini、SDXL）的提示詞，對應頁面「製作過程」的 v1～v3 |
| [`workflow/`](workflow/) | ComfyUI 工作流（`.json`）、產生工作流與底圖的程式、Live2D 綁定與背景修補腳本 |
| [`img/`](img/) | 網頁用的圖（全部轉成 `.webp`）；`iter/` 是迭代紀錄、`process/` 是過程圖 |
| `../../final/3d/` | 圖生 3D 的 A 字站姿圖提示詞與工具，見 [`final/3d/README.md`](../../final/3d/README.md) |

## 每張圖的來源

提示詞欄的「鍵」對應 `.md` 裡的小標題；直接打開那個 `.md` 就能看到完整的英文提示詞。

### A 組：21:9 展覽海報（工作流 `d20codex_krea2_workflow.json`）

| 圖 | 角色 × 規則 | 提示詞 | 底圖 |
|---|---|---|---|
| `img/work-00-pocket-dm.webp` | Pocket DM × 核心公式 | [`prompts_krea2.md`](prompts/prompts_krea2.md) 的 `01` | `k2_plate_01.png` |
| `img/work-c01-garaele.webp` | 嘉蕾兒修女 × 祝福術 | [`prompts_cast.md`](prompts/prompts_cast.md) 的 `c01` | `k2_plate_01.png` |
| `img/work-c02-agatha.webp` | 阿嘉莎 × 女妖的哀號 | `prompts_cast.md` 的 `c02` | `k2_plate_01.png` |
| `img/work-c03-halia.webp` | 哈莉亞 × 欺瞞 vs 洞察 | `prompts_cast.md` 的 `c03` | `k2_plate_02.png` |
| `img/work-c04-venomfang.webp` | 毒牙（擬人）× 毒息 | `prompts_cast.md` 的 `c04` | `k2_plate_01.png` |
| `img/work-c05-tymora.webp` | 幸運女神（擬人）× 大成功 | `prompts_cast.md` 的 `c05` | `k2_plate_01.png` |
| `img/work-c06-forge.webp` | 法術熔爐（擬人）× 魔法武器術 | `prompts_cast.md` 的 `c06` | `k2_plate_01.png` |

- 每段提示詞由 7 段組成：系列、版面、渲染、禁止事項 4 段整個系列共用（定義在 `prompts_krea2.py`），每位角色只換「角色、規則圖解、色票」3 段。
- 海報上的標題、規則名稱等文字不是 AI 畫的，是網頁用 HTML 排上去的（`src/templates/posters.html`），排字框同時蓋掉 AI 自己寫出的假字。
- 人物誌卡面 `cast/img/<key>.webp`（halia、garaele、agatha、venomfang、tymora、forge）是從同一張海報原圖裁出的 3:4 區塊。

### B 組：角色卡、人物誌、怪物圖鑑（提示詞都在 [`prompts_cast_b.md`](prompts/prompts_cast_b.md)）

| 圖 | 角色 | 鍵 | 工作流 | 底圖 |
|---|---|---|---|---|
| `img/char-pocket-dm.webp` | Pocket DM（說書人） | `pocket-dm` | `b_mascot_workflow.json` | `b_plate_portrait.png` |
| `img/char-aiden.webp` | 艾登・瓦倫（主角騎士） | `aiden` | `b_portrait_workflow.json` | `b_plate_portrait.png` |
| `cast/img/toblen.webp` | 托布倫・石丘 | `toblen` | `b_portrait_workflow.json` | `b_plate_portrait.png` |
| `cast/img/sildar.webp` | 席達・霍溫特 | `sildar` | `b_portrait_workflow.json` | `b_plate_portrait.png` |
| `cast/img/gundren.webp` | 剛德倫・岩尋 | `gundren` | `b_portrait_workflow.json` | `b_plate_portrait.png` |
| `cast/img/rune-sword.webp` | 凡戴爾符文長劍（道具） | `rune-sword` | `b_portrait_workflow.json` | `b_plate_portrait.png` |
| `cast/img/goblin.webp` | 克拉格莫哥布林 | `goblin` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/klarg.webp` | 熊地精首領・克拉格 | `klarg` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/ripper.webp` | 狼・撕裂者 | `ripper` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/glasstaff.webp` | 玻璃杖（伊爾諾） | `glasstaff` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/king-grol.webp` | 葛洛王 | `king-grol` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/hamun.webp` | 哈曼・寇斯特 | `hamun` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/venomfang-true.webp` | 毒牙（綠龍真身） | `venomfang-true` | `b_bestiary_workflow.json` | `b_plate_paper.png` |
| `cast/img/black-spider.webp` | 黑蜘蛛（納茲納） | `black-spider` | `b_bestiary_workflow.json` | `b_plate_paper.png` |

- Pocket DM 的外觀描述沿用 `prompts_krea2.py` 的 `CHARACTERS["pocket_dm"]`，所以海報和角色卡是同一個人。
- 遊戲左上角的頭像 `img/char-aiden-face.webp` 是從 `char-aiden.webp` 裁出的頭肩。

### 3D 用的 A 字站姿圖（提示詞在 [`final/3d/prompts_3d.md`](../../final/3d/prompts_3d.md)）

| 圖 | 鍵 | 工作流 |
|---|---|---|
| 艾登全身 A 字站姿 | `aiden-apose` | `final/3d/apose_workflow.json`（B 組人物誌工作流改成 denoise 1.0） |
| 哥布林全身 A 字站姿 | `goblin-apose` | 同上 |
| 艾登的長劍、圓盾 | `aiden-sword`、`aiden-shield` | 同上 |
| 哥布林彎刀 | `goblin-scimitar` | 同上 |

五張圖拼成 `img/3d-inputs.webp`。之後的 3D 流程見 [`final/3d/README.md`](../../final/3d/README.md)。

### 不是生成的圖

- `img/bg-<key>.webp`、`cast/img/<key>-bg.webp`：把海報上的角色挖掉、補好背景，給動態立繪疊在上面用。由 `workflow/make_bg.py` 產生（見下面「後製」）。
- `img/process/`：程式畫的底圖、拆層與閉眼的過程圖。
- 各週封面（`weeks/wXX/img/cover.webp`）是那一週自己的程式輸出或截圖組成的，不是 AI 生圖。

## 模型與工作流設定

### 模型（全部在 ComfyUI 裡用，實驗室 RTX 4090）

| 種類 | 檔名 | 來源 |
|---|---|---|
| 底模 | `krea2_turbo_fp8_scaled.safetensors` | Hugging Face `Comfy-Org/Krea-2`（`diffusion_models/`） |
| 文字編碼器 | `qwen3vl_4b_fp8_scaled.safetensors` | 同上（`text_encoders/`） |
| VAE | `qwen_image_vae.safetensors` | 同上（`vae/`） |

### LoRA（Civitai）

授權欄是 2026-12-13 從 Civitai 公開 API 讀到的模型設定；使用前請再到模型頁確認。

| LoRA 檔名 | Civitai 模型（作者） | 授權設定 |
|---|---|---|
| `krea2-masterpieces-v51` | [Aesthetic Quality Modifiers - Masterpiece](https://civitai.com/models/929497)（motimalu） | 不需署名；可商用生成圖 |
| `si_(wooupp)_000001000` | [Krea2 si_(wooupp) Style](https://civitai.com/models/2767709)（DOngPotato） | 不需署名；**不可商用**（含生成圖） |
| `z3zz4-k2-5_c1-st6000` | [Z3ZZ4 Krea 2](https://civitai.com/models/2771337)（storyAura） | 不需署名；可商用 |
| `houtei9_style_8000` | [画风 河底9 Houtei9 style【krea2】](https://civitai.com/models/2762845)（zsl2636880746945） | 不需署名；可商用 |
| `Detailer-KREA2` | [[KREA 2] Detail Slider](https://civitai.com/models/2729908)（alcaitiff） | 不需署名；可商用 |

`si_(wooupp)` 和 `houtei9` 是模仿特定畫師畫風的 LoRA。作品集是非商業用途，但放上網前仍要自己判斷是否合適。

### 各工作流的 LoRA 權重（「略過」＝節點保留但關閉，選取後 Ctrl+B 可打開比較）

| 工作流 | masterpieces | si_(wooupp) | z3zz4 | houtei9 | Detailer | 一採 denoise |
|---|---|---|---|---|---|---|
| `d20codex_krea2_workflow`（A 組海報） | 1.0 | 0.6 | 0.35 | 0.25 | 0.5 | 0.88 |
| `b_mascot_workflow`（Pocket DM 角色卡） | 1.0 | 0.6 | 0.35 | 0.25 | 0.5 | 1.0 |
| `b_portrait_workflow`（人物誌、道具） | 0.8 | 略過 | 略過 | 略過 | 0.5 | 0.92 |
| `b_bestiary_workflow`（怪物圖鑑） | 0.6 | 略過 | 略過 | 略過 | 0.3 | 0.86 |
| `final/3d/apose_workflow`（3D 輸入圖） | 0.8 | 略過 | 略過 | 略過 | 0.5 | 1.0 |

拿掉少女畫風的三個 LoRA，男性角色和盔甲才會是寫實比例。

### 採樣（所有工作流相同）

1. 一採：ER-SDE、12 步、CFG 1.0、scheduler `simple`、denoise 見上表，從底圖做圖生圖
2. 像素放大 1.25 倍 → 二採：Euler、8 步、denoise 0.35
3. 三採：Euler、6 步、denoise 0.15
4. 長邊放大到 3840（Lanczos）

Krea 2 Turbo 用 CFG 1，反向提示詞不起作用，所以「不要什麼」直接寫在正向提示詞的最後一段。
種子先用隨機抽構圖，挑到構圖後改成固定種子細修。

## 重現步驟

1. **下載模型**：上面三個 Krea 2 模型放進 `ComfyUI/models/` 對應資料夾；五個 LoRA 放進 `ComfyUI/models/loras/krea2/`。Civitai 下載需要自己的 API 金鑰，不要把金鑰寫進任何檔案。
2. **產生底圖**（只需要 NumPy、Pillow）：
   - A 組：`python workflow/make_plates_krea2.py <ComfyUI>/input` → `k2_plate_01.png`～`05`
   - B 組：`python workflow/make_plates_b.py <ComfyUI>/input` → `b_plate_portrait.png`、`b_plate_paper.png`
3. **產生工作流與提示詞**（改了提示詞才需要重跑；倉庫裡的檔案已是最新）：
   - `python prompts/prompts_cast.py` → `prompts/prompts_cast.md`
   - `python workflow/build_workflow_krea2.py` → `workflow/d20codex_krea2_workflow.json`、`prompts/prompts_krea2.md`
   - `python workflow/build_workflow_b.py` → 三個 `b_*_workflow.json`、`prompts/prompts_cast_b.md`
   - `python final/3d/prompts_3d.py`（在倉庫根目錄）→ `final/3d/apose_workflow.json`、`final/3d/prompts_3d.md`
4. **出圖**：把工作流拖進 ComfyUI，在「正向提示詞」節點貼上 `.md` 裡對應的那一段，選對底圖，按 Queue。
5. **檢查**：照 `design/角色設定規劃-A組.md` 每位角色的「一眼辨識點」和「AI 容易出錯的地方」逐項看；不過就重抽。
6. **存檔**：挑好的圖轉成 `.webp` 存到上面表格的路徑，再執行 `python src/build.py` 更新網頁。

## 後製

### 動態立繪（Live2D 風格）

1. **拆層**：在實驗室主機用 See-Through（shitagaki-lab）的 ComfyUI 節點把海報上的角色拆成圖層 PSD。同一個角色拆兩次：近景（頭到腰，臉部解析度高）和寬景（包含雙手）。
2. **合併與閉眼**：`workflow/build_rig_psd.py` 把兩次拆層合成一個綁定 PSD，隱藏 See-Through 憑空補出的圖層，並畫專屬的閉眼圖層。六位角色實際用的裁切值寫在 `workflow/build_all.sh`。
3. **放進引擎**：綁定 PSD 與位置資訊放到 `live2d/engine/models/<key>.psd`、`<key>.json`，再執行 `python live2d/engine/tools/pack_models.py` 產生直接開檔（file://）用的 `.psd.js`。引擎是 Anime2.5DRig 的修改版，改動見 `live2d/engine/NOTICE-d20修改.md`。
4. **補背景**：`python weeks/w12/workflow/make_bg.py <原始海報資料夾>`，用綁定 PSD 所有圖層的聯集當遮罩，把角色從海報挖掉、用影像金字塔補色，輸出 `img/bg-<key>.webp` 與 `cast/img/<key>-bg.webp`。

### 不在倉庫裡的東西

- 原始輸出的全尺寸 PNG（每張 10～30 MB）與拆層前的 PSD：只放轉好的 `.webp` 和綁定 PSD。
- 模型與 LoRA 權重：依各自授權自行下載。
- See-Through 的 ComfyUI 節點：只在實驗室主機上使用，不重新散布。
