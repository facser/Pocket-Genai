# Pocket DM — 結合 RAG、Multi-Agent 與 Three.js 的 DND 5e 單人跑團系統

改編新手模組《失落的凡戴爾礦坑》第一章〈哥布林之箭〉：**石丘旅店接任務 → 三豬小徑伏擊戰 → 克拉格莫藏身洞首領戰**。

> 非官方同人改編，與 Wizards of the Coast 無關，亦未經其認可。D&D 與模組中的角色、地名為 Wizards of the Coast 的商標與智慧財產；規則術語引用自 SRD 5.1（CC-BY-4.0）。敘事一律以自己的話改寫，不收錄官方模組原文或美術。
玩家可以點選劇情按鈕，也可以在輸入框用自己的話宣告行動，由兩階段 Agent 拆解檢定、Python 真實擲骰、DM 生動敘事。

## 資料夾結構

```
期末專案/                     ← 整個資料夾推上 GitHub，開啟 GitHub Pages 即可
├── index.html               前端：Three.js 3D 虛擬桌面＋瀏覽器直連 Gemini（單一檔案）
├── config.js                前端設定：AI 後端網址、.glb 模型路徑
├── .nojekyll                讓 GitHub Pages 原樣提供檔案
├── data/
│   └── rules_fallback.json  28 條自己改寫的規則摘要（瀏覽器模式檢索用）
├── models/                  放 .glb 模型（可留空，會自動改用內建模型）
├── backend/                 Python 後端（GitHub Pages 不會執行它，放著不影響）
│   ├── app.py               FastAPI：/api/turn、/api/health、Gradio 偵錯台
│   ├── agents.py            規劃 Agent ＋ 敘事 Agent（Gemini）＋ 數字稽核
│   ├── tools.py             roll_dnd_checks / roll_attack / update_character
│   ├── rag.py               EmbeddingGemma + FAISS 檢索（自動辨識 rag-data.zip）
│   ├── rules_fallback.py    內建規則摘要（FAISS 無法載入時的備援）
│   ├── build_index.py       從《玩家手冊》PDF 重建索引
│   ├── gradio_console.py    Gradio 偵錯台
│   ├── test_core.py         單元測試
│   └── requirements.txt
└── colab/PocketDM_Colab.ipynb  在 Colab 一鍵啟動後端並產生 https 網址
```

## 執行方式

| 方式 | AI 規劃與敘事 | 規則檢索 | 需要伺服器 |
|---|---|---|---|
| **GitHub Pages ＋ 玩家自己的 Gemini 金鑰**（預設） | Gemini 2.5 Flash，瀏覽器直連 | Gemini embedding ＋ 28 條規則摘要 | 不需要 |
| **只開 GitHub Pages、沒有金鑰** | 瀏覽器內建模擬 Agent（關鍵字） | 規則摘要（關鍵字） | 不需要 |
| **GitHub Pages ＋ Colab 後端**（選用） | Gemini 2.5 Flash | EmbeddingGemma + FAISS（完整規則書） | Colab |
| **本機／實驗室主機**（選用） | Gemini 2.5 Flash | EmbeddingGemma + FAISS | 本機 |

右上角徽章顯示目前模式：🟢 Gemini（直連或後端）／ 🟡 後端模擬（後端沒設金鑰）／ 🟠 瀏覽器模擬。
Gemini 額度用完、金鑰無效或斷線時，那一回合會自動改用瀏覽器模擬，遊戲不會卡住。

### 0. 玩家自備金鑰（不需要後端）
1. 到 [Google AI Studio](https://aistudio.google.com/apikey) 建立免費的 Gemini API 金鑰。
2. 在遊戲「⚙️ 設定 → Gemini API 金鑰」貼上，按「測試金鑰」。
3. 金鑰只存在自己的瀏覽器：預設關掉分頁就清掉，勾「在這台電腦記住金鑰」才會長期保存；「清除」按鈕會立刻刪掉。
4. 建議建一把專用金鑰，並在 Google Cloud 主控台把它限制為只能從遊戲網址使用（HTTP 參照網址限制）。

瀏覽器版的規劃提示詞、驗證規則（`validatePlan`）和敘事規則與 `backend/agents.py` 相同；改其中一邊時記得兩邊一起改。
完整提示詞整理在 [`PROMPTS.md`](PROMPTS.md)；改完提示詞執行 `python final/source/export_prompts.py` 重新產生，文件最後會列出前後端兩份還沒同步的行。

### 1. GitHub Pages
1. 把整個資料夾推到 GitHub 倉庫。
2. Settings → Pages → Source 選 `main` 分支、`/ (root)`。
3. 開啟 `https://<帳號>.github.io/<倉庫>/`。

### 2. 串接 Colab 後端（選用）
1. 在 Colab 開啟 `colab/PocketDM_Colab.ipynb`，於「密鑰」設定 `GEMINI_API_KEY` 與 `HF_TOKEN`。
2. 依序執行，上傳第八週的 `rag-data.zip`。
3. 第 5A 格會印出 `https://xxxx.trycloudflare.com`。
4. 在遊戲「⚙️ 設定 → AI 後端 API 網址」貼上並按「測試連線」（或寫進 `config.js` 的 `API_BASE` 再推上 GitHub）。

> GitHub Pages 是 https，後端網址也必須是 https；cloudflared 的免費網址每次重開 Colab 都會改變。

### 3. 本機執行（選用）
```bash
cd backend
pip install -r requirements.txt
export GEMINI_API_KEY=你的金鑰      # Windows PowerShell：$env:GEMINI_API_KEY="..."
export RAG_DATA=/path/to/rag-data.zip
uvicorn app:app --port 8000
# 開啟 http://localhost:8000 （後端會一併提供前端頁面）
# Gradio 偵錯台：http://localhost:8000/gradio
```

## 一回合的流程

```
玩家宣告「我用撬棍撬開木柵門，然後喝下治療藥水」
   │  前端送出：角色卡、背包、看得到的物件、交談對象、戰鬥資源、隱藏劇本條件（含 DC）、敵人距離
   ▼
① 規劃 Agent（Gemini 結構化 JSON）
   checks: [{ability: STR, skill: 運動, dc: 12, items: [撬棍]}]
   use_items: [治療藥水]   story_action: PUSH_OPEN_GATE
   │  validate_plan：劇本選項的 DC 一律以劇本為準、道具只認背包裡有的、非戰鬥不能攻擊
   ▼
② Python 工具層
   roll_dnd_checks → 撬棍依道具目錄給「優勢」，LLM 無法自行加值
   update_character → 2d4+2 治療、扣除藥水
   search_dnd_rules → 檢索「撬棍」「運動檢定」「治療藥水」
   ▼
③ 敘事 Agent（Gemini，台灣繁體中文）
   數字稽核：敘事中出現工具結果以外的數字 → 要求重寫；兩次未過改用模板
   ▼
前端：3D d20 擲骰動畫 → 同步 HP／背包 → 木柵門打開、巢穴火堆亮起 → 顯示敘事
```

## 測試
```bash
cd backend && python test_core.py
```
