# 從一顆 d20 到 AI 地下城主：Pocket DM 法典

政大「文字與圖像生成原理」2026 秋季學期的個人作品集。每一週的作業都拿來解決 D&D 的一小塊問題，最後組成一位能陪你跑完整場冒險的 AI 地下城主 **Pocket DM**，冒險改編自新手模組《失落的凡戴爾礦坑》第一章〈哥布林之箭〉。

- 網站入口：[`index.html`](index.html)（GitHub Pages 直接提供，也可以直接開檔 file://）
- 遊戲：[`final/play/index.html`](final/play/index.html)。在遊戲的「⚙️ 設定」貼上自己的免費 Gemini 金鑰，就由 AI 當 DM；不填也能玩（瀏覽器內建的模擬 Agent）

## 章節

| 頁面 | 主題 | 程式與資料 |
|---|---|---|
| [`weeks/w01`](weeks/w01/index.html) | 優勢值多少？ | `w01_advantage.ipynb` |
| [`weeks/w02`](weeks/w02/index.html) | 角色卡讀卡機 | `w02_sheet_reader.ipynb`、`model/`、`reader.js` |
| [`weeks/w03`](weeks/w03/index.html) | 找不到 DM 的玩家 | |
| [`weeks/w04`](weeks/w04/index.html) | 三小時的冒險 | `modules/`（Gemini、GPT 寫的冒險模組） |
| [`weeks/w05`](weeks/w05/index.html) | Pocket DM v0.1 | `play/` |
| [`weeks/w06-07`](weeks/w06-07/index.html) | 會查規則書的 DM（RAG） | `w06-07_rules_rag.ipynb`、`index_report.json` |
| [`weeks/w08`](weeks/w08/index.html) | 真的擲骰（工具 Agent） | `w08_tool_agent.ipynb`、`traces.json` |
| [`weeks/w09`](weeks/w09/index.html) | 給 AI 的協作規範 | `site/AGENTS.md` |
| [`weeks/w10`](weeks/w10/index.html) | 一顆 d20 開始的冒險（LLM Wiki） | `llm-wiki/`、`workflow/`、`run-log/` |
| [`weeks/w12`](weeks/w12/index.html) | 《d20 法典》統一風格圖像 | [`weeks/w12/README.md`](weeks/w12/README.md) |
| [`final`](final/index.html) | Pocket DM 期末專案 | [`final/source/README.md`](final/source/README.md) |
| [`cast`](cast/index.html) | 冒險人物誌 | 圖的來源見 `weeks/w12/README.md` |

## 提示詞在哪裡

| 內容 | 文件 | 產生它的程式 |
|---|---|---|
| A 組角色海報（嘉蕾兒、阿嘉莎、哈莉亞、毒牙、幸運女神、法術熔爐） | [`weeks/w12/prompts/prompts_cast.md`](weeks/w12/prompts/prompts_cast.md) | `prompts_cast.py` |
| Pocket DM 海報與共用版面區塊 | [`weeks/w12/prompts/prompts_krea2.md`](weeks/w12/prompts/prompts_krea2.md) | `prompts_krea2.py` |
| B 組：Pocket DM 角色卡、艾登與 NPC、符文長劍、哥布林與其他怪物 | [`weeks/w12/prompts/prompts_cast_b.md`](weeks/w12/prompts/prompts_cast_b.md) | `prompts_cast_b.py` |
| 3D 用的艾登、哥布林 A 字站姿與武器 | [`final/3d/prompts_3d.md`](final/3d/prompts_3d.md) | `prompts_3d.py` |
| 早期三輪（Gemini、SDXL） | [`weeks/w12/prompts/archive/`](weeks/w12/prompts/archive/) | — |
| 遊戲裡給 Gemini 的規劃／敘事提示詞 | [`final/source/PROMPTS.md`](final/source/PROMPTS.md) | `final/source/export_prompts.py` |
| 角色設計規劃（為什麼這樣設計） | [`weeks/w12/design/`](weeks/w12/design/) | — |

模型、LoRA、採樣參數與重現步驟見 [`weeks/w12/README.md`](weeks/w12/README.md)；圖生 3D 流程見 [`final/3d/README.md`](final/3d/README.md)。

## 建置

網頁原始碼在 `src/`（Jinja2 範本），輸出就是倉庫裡的各個 `index.html`：

```bash
pip install jinja2
python src/build.py
```

建置時也會把 JSON、`.glb` 等資料另存成 `.js`，讓網頁直接開檔（file://）時也讀得到。建置時會在本機產生缺圖的欄位清單 `ASSETS-TODO.md`（不放進倉庫）。

## 授權與聲明

- 本作品為非官方同人創作，與 Wizards of the Coast 無關，亦未經其認可。Dungeons & Dragons、《失落的凡戴爾礦坑》及相關角色為 Wizards of the Coast 之商標與智慧財產；依其 Fan Content Policy 非商業使用。角色外觀是我們的設計，沒有使用官方美術或劇本原文。
- 規則術語引用自 SRD 5.1（CC-BY-4.0）。遊戲裡的規則摘要是自己改寫的；《玩家手冊》原文與其向量索引不放進倉庫。
- 第三方模型與工具的授權（Krea 2、LoRA、Hunyuan3D-2.1、Mixamo、Anime2.5DRig、Three.js 等）列在第 12 週頁面的「工具與授權」與各資料夾的 README。
- 遊戲的紙藝畫面（十字紙卡樹、厚紙立牌、移軸景深、暖色暗部與紙紋）參考 [xikhar/papercraft](https://github.com/xikhar/papercraft)（MIT）的做法，程式為自行改寫成 Three.js r128 版本，沒有複製其原始碼。
- 倉庫裡沒有任何 API 金鑰。
