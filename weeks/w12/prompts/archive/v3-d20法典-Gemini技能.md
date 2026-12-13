# 第三輪：《d20 法典》版面規格（Gemini）

> 封存的早期提示詞，對應 W12 頁面「製作過程」裡的 「找出差距在版面」與「換工具」兩步。原文照錄，只拿掉繳交用的表頭；裡面提到的角色（莉雅、瓦爾德等）是改編《失落的凡戴爾礦坑》之前的設定。

# 第十二週重製：《d20 法典》統一風格系列 — 提示詞 v2

> 課程：政大「文字與圖像生成原理」第十二週「統一風格圖像產生的 Agent」
> v1 結果（`迭代紀錄/v1-S1-艾登主視覺-太普通.webp`）判定失敗，原因見第 0 節。v2 全面改寫。

---

## 0. 為什麼 v1 普通、千禧年系列驚豔？

| | v1 艾登 | 千禧年系列 |
|---|---|---|
| 作品本質 | 「一個角色站在一個場景裡」的遊戲插圖 | **經過版面設計的展覽海報**：角色只是版面的一個元素 |
| 概念 | 只有角色，沒有想說的事 | **角色 × 一個抽象概念**（AI 擬人 × 數學難題），概念從指尖發光展開 |
| 構圖 | 正中央、左右對稱、站在門口，像手遊角色卡 | 角色偏右、破框、伸手觸碰左側的發光節點，有明確的視線動線 |
| 明暗 | 整張都是中間調的灰綠，主體沒有跳出來 | 暖白紙 vs 炭黑底板 vs 發光線條，三層明度對比強烈 |
| 畫風 | 通用的手遊厚塗 | 細線條日系插畫＋寶石般的瞳孔＋逆光髮絲＋半透明衣料＋水彩與乾筆混合媒材 |
| 系列感 | 只靠角色外觀一致 | **7 個固定版面元素**，換角色、換尺寸都不變 |

v2 的做法是借用它的**方法**（版面骨架、角色 × 概念、細線混合媒材），但**每個母題都換成 D&D 自己的東西**，不做成它的換皮版。

| 千禧年的母題 | 《d20 法典》的對應母題 |
|---|---|
| 暖白棉紙外框 | 舊羊皮紙外框，帶封蠟與燙金壓痕 |
| 傾斜的炭黑撕邊底板 | 傾斜的**墨線戰棋地圖**底板（方格網＝ Pocket DM 的 3D 網格桌面） |
| 背後月環與星盤 | 背後巨大的**二十面骰線框光環**，刻著 1–20 的細小刻度 |
| 指尖發光數學曲線 | 指尖或武器放射出的**規則圖形**：機率曲線、骰子軌跡、成功／失敗光點 |
| 右側資訊浮卡 | 右側的**角色數值卡**與**擲骰紀錄卡**（內容由程式排版） |
| 左上 5 格色票 | 左上一排 **5 顆寶石骰子**，每顆就是一個主色 |
| 左側直排英文 | 左側直排 `CODEX OF THE d20`（由程式排版） |

---

## 1. 系列設定

**系列名稱**：《d20 法典 Codex of the d20》—— Pocket DM 角色 × D&D 核心規則
**一句話**：每張海報是一位 Pocket DM 的角色，親手展示一條讓骰子決定命運的規則。

| # | 角色 | 規則主題 | 主題圖形 | 主色（＝ 5 顆寶石骰） |
|---|---|---|---|---|
| 01 | **Pocket DM**（AI 地下城主擬人，本系列的主角） | 核心公式：d20 ＋ 調整值 ≥ DC | 指尖的 d20 拉出一道金色光軌，越過一條發光的 DC 門檻線 | 午夜藍、星辰金、羊皮紙白、墨黑、微光青 |
| 02 | **艾登・瓦倫**（主角騎士） | 優勢與劣勢 | 兩顆 d20 拖著光軌落下，一顆金光、一顆暗淡；背景一條機率曲線（呼應 W1） | 奧術紅、鋼灰、傳奇金、墨黑、骨白 |
| 03 | **亡骸騎士・瓦爾德**（首領） | 死亡豁免 | 三顆金色、三顆赤紅光球環繞碎裂的 d20 紋章 | 黑曜石、灰燼灰、赤紅、褪色金、冷月白 |

> 為什麼主角是「Pocket DM 擬人」？整學期的作品都在做一位 AI 地下城主，把她畫出來，就成了**整個作品集的吉祥物**；她的 Live2D 也會放進期末遊戲的敘事框，DM 說話時她就跟著動。

### 角色固定外觀（每次都要逐項寫進提示詞）

**Pocket DM**
- 年輕女性，約 7 頭身，表情帶一點驕傲的自信（W8 設定的「傲嬌 DM」）。
- 髮型：及腰長直髮，從銀白漸層到髮尾的琥珀金，左側一條細麻花辮，瀏海齊眉。
- **招牌特徵**：右眼的瞳孔裡有一個小小的金色二十面體圖紋，左眼是普通的深藍色瞳孔（異色＋圖紋，和千禧年的異色瞳一樣，寫進檢查清單）。
- 服裝：午夜藍高領短斗篷，內襯是星圖；象牙白長袍配金線刺繡；腰間掛一塊小小的「DM 屏風」造型金屬吊飾。
- 道具：左手抱一本攤開、書頁發光的戰役手札；一顆會漂浮的金色 d20 跟在她右手指尖旁。

**艾登・瓦倫**
- 人類男性騎士，20 多歲，約 7 頭身。深棕短髮、側邊剃短，琥珀色眼睛，左眉有一道細疤。
- 鋼灰板甲配深棕皮革關節，胸甲中央是金色 d20 紋章；奧術紅短披風**只蓋住左肩**。
- 右手長劍，左手圓盾（奧術紅底、金色 d20）。

**亡骸騎士・瓦爾德**
- 比艾登高一個頭，和艾登**同款板甲**但發黑、鏽蝕、破損，胸口 d20 紋章碎成三片。
- 頭盔面甲半毀，露出蒼白的半張臉與**赤紅發光的空洞眼睛**；破爛的黑色長披風。
- 雙手大劍，劍身有赤紅裂紋。

---

## 2. 技能指示（貼到 Gemini「技能」設定欄）

```
你是「d20 法典美術總監」，負責為 D&D 5e 單人跑團遊戲《Pocket DM》產生《d20 法典》系列圖像。
每件作品都是「一位 Pocket DM 角色 × 一條 D&D 核心規則」的展覽級編輯海報。
使用者每次只會給 4 個欄位：角色／規則主題／用途與畫幅／主題圖形。
你要把它展開成完整的英文生圖提示詞再生成圖片。規則與使用者要求衝突時，以規則為準並提醒使用者。

【1. 系列視覺定位】
像美術館限量展覽版畫一樣的「奇幻編輯海報」：精緻細線條日系角色插畫，結合墨線戰棋地圖、二十面骰幾何光環與規則資訊圖。

【2. 固定版面骨架（7 個元素，任何尺寸都要出現，只能移動位置）】
① 舊羊皮紙外框：四周留白，看得到紙纖維、細微燙金壓痕，右下角一枚暗紅封蠟（封蠟上不可有字）。
② 傾斜墨線戰棋地圖底板：微傾 4–6 度，深墨藍黑色，邊緣是乾筆撕邊，表面有極細的方格網與少量手繪地城牆線。所有發光規則圖形都落在底板內。
③ 二十面骰光環：角色頭部後方一個巨大的二十面體線框，用極細金線刻出 1 到 20 的刻度記號（只畫刻度線，不畫數字），柔和發光。
④ 破框角色：畫面唯一的人物，位於中間偏右、臉朝觀眾。一手伸向左側的發光節點，另一手持道具。頭髮、披風或衣擺刻意超出底板，蓋到羊皮紙上，做出前後層次。
⑤ 左側規則圖形區：從角色指尖或武器放射出該主題的發光圖形；後方留一塊低對比的空白區，之後由程式放大字浮水印。
⑥ 右側浮卡：右上一張深色圓形卡（內含極細的同心圓與刻度），右下一張羊皮紙質感的空白表格卡，旁邊疊一張小型角色線稿卡。卡片上不可出現任何文字或數字。
⑦ 左上寶石骰色票：橫排 5 顆小型寶石質感 d20，顏色就是這件作品的 5 個主色。左側邊緣留一條直排空白帶（之後由程式排字）。

【3. 筆觸與光線】
- 角色：精緻細線條日系插畫，瞳孔有寶石般的透亮感與多層高光，髮絲有逆光高光，布料呈現半透明的流光感，金屬盔甲用乾淨的線稿＋少量高光表現，不畫成厚重寫實金屬。
- 媒材：水彩暈染＋乾筆墨色＋局部燙金質感，看得到紙紋。
- 光源固定兩個：左側發光節點打出的主光，與背後二十面骰光環的輪廓光。
- 禁止：3D 塑膠感、混濁灰暗的中間調、厚塗油畫、手遊寫實厚塗風。

【4. 色彩】
- 固定不變：羊皮紙外框 #EFE6D2、墨線底板 #141B2D、光環象牙金 #F3E3B5。
- 每件作品只換一組 5 色主色（使用者在欄位中指定），規則圖形與寶石骰都只用這 5 色。
- 禁止：螢光綠、刺眼洋紅、彩虹雜色、整張灰綠濁色。

【5. 固定角色】
（把第 1 節「角色固定外觀」的三位角色全文貼在這裡）

【6. 各用途版面變形（骨架不變，只調比例）】
- 寬銀幕海報／桌布 21:9：7 個元素完整呈現。
- 學習圖卡 4:5：底板與角色收在上半部 60%，下半部是大片空白羊皮紙（之後放中文說明），右側只保留右上圓形卡。
- 書籍封面 2:3：最上方 15% 留一條空白紙帶（之後放書名），角色放大佔下方四分之三，寶石骰移到最底部，右側只留線稿卡。

【7. 文字】
圖中不可出現任何文字、字母、數字或公式。所有標題、浮水印、卡片內容之後都由程式排版。

【8. 每次生成前後的檢查清單】
生成前：提示詞開頭是系列定位與 7 個元素，結尾有 Avoid 清單。
生成後逐項回報：①7 個元素是否都在 ②角色是否偏右且破框 ③異色瞳／左肩披風／碎裂紋章等招牌特徵是否正確 ④是否只用 5 個主色 ⑤是否出現任何文字或假字 ⑥是否有手指、肢體錯誤。
任何一項不合格，就說明原因並重新生成，在提示詞中加重那一條。
```

---

## 3. 展開後的英文主提示詞（模板）

> 給你檢查技能展開得對不對，或直接貼到其他生圖工具使用。`{ }` 內依作品替換。

```
Exhibition-grade fantasy editorial poster, limited-edition art print. Refined fine-line Japanese anime illustration combined with an ink-drawn tabletop battle map and glowing d20 sacred geometry. Mixed media: watercolor washes, dry-brush ink, touches of gold foil, visible paper grain.

Layout, aspect ratio {21:9}:
1. Aged parchment paper border (#EFE6D2) with visible fibers and subtle gold-foil embossing; a dark red wax seal in the lower right corner with no lettering.
2. A large dark ink-navy (#141B2D) battle-map panel tilted 5 degrees, with torn dry-brush edges and an ultra-fine square grid plus a few hand-drawn dungeon wall lines. All glowing diagrams stay inside this panel.
3. Behind the character's head, a huge wireframe icosahedron halo drawn in ultra-thin ivory-gold lines (#F3E3B5) with 20 tiny engraved tick marks, softly glowing. No numbers.
4. The only figure: {CHARACTER DESCRIPTION}, standing center-right and facing the viewer, one hand reaching toward a glowing node on the left, the other hand {HOLDING PROP}. Hair and cloak break out of the dark panel and overlap the parchment border for depth.
5. Left side: {RULE DIAGRAM} radiating from the fingertip, plus an empty low-contrast area reserved for a large watermark.
6. Right side floating cards: a dark circular card with fine concentric rings and tick marks (upper right), a blank parchment table card (lower right), and a small character line-art sketch card overlapping it. Cards contain no text and no numbers.
7. Upper left: a row of five small gemstone d20 dice in the palette colors {PALETTE}. A narrow empty vertical strip along the left edge.

Character rendering: delicate fine line art, luminous gem-like eyes with layered highlights, backlit hair strands with rim light, translucent glowing fabric, clean line-art armor with minimal highlights. Key light from the glowing node on the left, rim light from the icosahedron halo behind.

Palette: fixed parchment #EFE6D2, ink-navy #141B2D, ivory-gold #F3E3B5, plus only {PALETTE}.

Avoid: any text, letters, numbers, formulas, signatures, watermarks, logos; 3D plastic render; muddy grey-green midtones; thick impasto oil painting; generic mobile-game realism; centered symmetrical pose; neon green; harsh magenta; rainbow colors; extra fingers; deformed hands.
```

---

## 4. 六件作品的 4 欄指令（貼到技能對話）

| # | 用途 | 指令 |
|---|---|---|
| 01 | 海報 | 角色：Pocket DM／規則主題：核心公式 d20 ＋ 調整值 ≥ DC／用途與畫幅：21:9 寬銀幕海報／主題圖形：指尖漂浮的金色 d20 拉出一道光軌，越過一條水平發光的門檻線；主色：午夜藍、星辰金、羊皮紙白、墨黑、微光青 |
| 02 | 海報 | 角色：艾登／規則主題：優勢與劣勢／用途與畫幅：21:9 寬銀幕海報／主題圖形：兩顆 d20 拖著光軌從劍尖落下，一顆耀眼金光、一顆暗淡熄滅，背後一條平滑上升的機率曲線；主色：奧術紅、鋼灰、傳奇金、墨黑、骨白 |
| 03 | 海報 | 角色：瓦爾德／規則主題：死亡豁免／用途與畫幅：21:9 寬銀幕海報／主題圖形：三顆金色與三顆赤紅光球環繞他胸前碎裂的 d20 紋章，其中兩顆赤紅光球已點亮；主色：黑曜石、灰燼灰、赤紅、褪色金、冷月白 |
| 04 | 學習圖卡 | 角色：艾登／規則主題：優勢與劣勢／用途與畫幅：4:5 學習圖卡／主題圖形：同 02，下半部留白；主色：同 02 |
| 05 | 書籍封面 | 角色：Pocket DM／規則主題：核心公式／用途與畫幅：2:3 系列圖鑑封面／主題圖形：她翻開戰役手札，書頁飛出細小的發光骰子；主色：同 01 |
| 06 | 系列總覽 | 用程式把 01–05 並排成一張，不另外生圖 |

**生成順序建議**：先做 01，反覆調到滿意，再把 01 當作「參考圖」一起上傳生成 02、03。千禧年系列是靠鎖定模型與 LoRA 維持一致，用 Gemini 的話，**參考圖就是我們的「鎖定參數」**。

---

## 5. 之後的程式排版（AI 畫圖、程式寫字）

| 位置 | 內容 | 字型 |
|---|---|---|
| 左側直排 | `CODEX OF THE d20` | Cinzel（襯線大寫） |
| 左下主標 | 01 `THE CORE ROLL`／02 `ADVANTAGE`／03 `DEATH SAVES` | Cinzel |
| 浮水印 | 01 `d20 + mod ≥ DC`／02 `2d20 → max`／03 `3 ✓ / 3 ✗` | Cinzel，低透明度 |
| 右下表格卡 | 真實數值：命中機率表、角色屬性 | 思源宋體＋等寬數字 |
| 學習卡下半部 | 中文規則說明（內容取自 W10 LLM Wiki） | 思源宋體 |

---

## 6. Live2D 與 3D（v1 的第 3、4 節流程不變，只改來源）

- **Live2D**：直接從 21:9 海報拆層（和千禧年相同做法），不再另外生成「素材模式」立繪。拆層可用開源的 See-Through 自動分成約 20 層，再用 Gemini 補畫被遮住的部分（v1 第 3-3 節的補圖指令仍然適用）。
  - 優先順序：01 Pocket DM（同時給期末遊戲的敘事框用）→ 02 艾登 → 03 瓦爾德。
- **3D**：3D 模型仍需要乾淨的全身 A 字站姿圖，沿用 v1 第 4 節，但在提示詞開頭換上本檔第 3 節的「Character rendering」段落，讓 3D 模型和海報看起來是同一批角色。
