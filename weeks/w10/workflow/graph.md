# Loop／Graph 設計說明

## 一、流程圖（修正後的最終版）

```mermaid
flowchart TD
    N0["N0 脈絡確認<br/>讀使用者過去作業、規範檔<br/>(第九週 AGENTS.md、期末專案)"]:::new
    N1["N1 討論範圍<br/>主題／受眾／版本／核心問題<br/>→ 00-discussion.md"]
    N2["N2 取得資料<br/>WebSearch → WebFetch"]
    N3{"N3 來源閘門<br/>是 2014 規則嗎？<br/>官方或可信？非 PRC？"}:::new
    N4["N4 Ingest<br/>寫 raw/sNN 筆記<br/>(自己的話＋版本欄位)"]
    N5["N5 整合進 Wiki<br/>概念頁＋[Sx] 引用<br/>更新 index、log"]
    N6{"N6 lint_wiki.py<br/>連結／孤兒頁／用語／簡體字<br/>數字 ↔ raw 來源追溯"}
    T{"T 分診<br/>內容錯？還是檢查器錯？"}:::new
    FIX["修檢查器<br/>(誤判規則)"]:::new
    N7["N7 查詢 Wiki<br/>依 index 教學順序<br/>→ slides/outline.md"]
    N8{"N8 大綱檢查<br/>8 個核心問題都有覆蓋？"}
    N9["N9 生成 HTML 簡報<br/>每張 data-wiki"]
    N10{"N10 check_slides.py<br/>結構／data-wiki 存在<br/>數字 ↔ wiki 追溯／用語"}
    N11{"N11 視覺檢查<br/>render_check.py 截圖＋溢出<br/>＋人工看截圖、點互動"}
    DONE(["完成：推上 GitHub Pages"])

    N0 --> N1 --> N2 --> N3
    N3 -- "否：2024 規則／衝突／低品質" --> N2
    N3 -- "是" --> N4 --> N5 --> N6
    N6 -- "ERROR" --> T
    T -- "內容錯" --> N5
    T -- "檢查器錯" --> FIX --> N6
    N6 -- "通過" --> N7 --> N8
    N8 -- "缺問題" --> N7
    N8 -- "wiki 沒有這個知識" --> N2
    N8 -- "通過" --> N9 --> N10
    N10 -- "ERROR" --> T2{"分診"}:::new
    T2 -- "排版／文字" --> N9
    T2 -- "大綱漏洞" --> N7
    T2 -- "wiki 缺數字" --> N5
    T2 -- "檢查器錯" --> FIX2["修檢查器"]:::new --> N10
    N10 -- "通過" --> N11
    N11 -- "版面／互動問題" --> N9
    N11 -- "通過" --> DONE
    N1 -. "使用者介入：改題" .-> N0

    classDef new fill:#4c0519,stroke:#fb7185,color:#fff
```

> 紅色節點是「實際跑過一次後才加上去的」，見第四節。

## 二、文字版流程

```
N0 脈絡確認 → N1 討論 → N2 取得資料 → N3 來源閘門 → N4 Ingest → N5 整合 Wiki
   → N6 lint ──(失敗)→ 分診 → 回 N5 或修檢查器
   → N7 查詢 Wiki 產生大綱 → N8 大綱檢查 ──(失敗)→ N7／N2
   → N9 生成 HTML → N10 check_slides ──(失敗)→ 分診 → N9／N7／N5／修檢查器
   → N11 視覺檢查 ──(失敗)→ N9
   → 完成
```

| 節點 | 誰做 | 產出 | 工具 |
|---|---|---|---|
| N0 脈絡確認 | AI | 使用者風格、譯名、世界觀 | 讀第九週 `AGENTS.md`、期末專案 `README.md`、`rules_fallback.json` |
| N1 討論 | 人＋AI | `llm-wiki/00-discussion.md` | 對話 |
| N2 取得資料 | AI | 搜尋結果 | WebSearch、WebFetch |
| N3 來源閘門 | AI（依 `AGENTS.md` 第 4 節） | 收／不收、版本警示 | 人工判斷規則 |
| N4 Ingest | AI | `llm-wiki/raw/s01～s09` | — |
| N5 整合 Wiki | AI | `llm-wiki/wiki/*.md` | — |
| N6 Wiki 檢查 | 程式 | 報告 | `tools/lint_wiki.py` |
| N7 查詢 Wiki | AI | `slides/outline.md` | 依 `wiki/index.md` 教學順序 |
| N8 大綱檢查 | 人＋AI | 勾選清單 | `outline.md` 底部 |
| N9 生成簡報 | AI | `slides/index.html` | — |
| N10 簡報檢查 | 程式 | 報告 | `tools/check_slides.py` |
| N11 視覺檢查 | 程式＋人 | 截圖 | `tools/render_check.py`（Playwright）＋人工看圖 |

一鍵跑完所有檢查節點：`tools/run_checks.sh`（任何一關失敗就停）。

## 三、設計問題回答

### 哪些步驟會重複執行？
1. **N2 → N3 → N4（ingest 迴圈）**：每加一篇來源就跑一次；被 N3 擋下的來源回到 N2 換一篇。
2. **N5 ⇄ N6（Wiki 修正迴圈）**：本次跑了 3 輪（ERROR 18 → 1 → 0）。
3. **N9 ⇄ N10 ⇄ N11（簡報修正迴圈）**：本次 check_slides 2 輪、視覺檢查 1 輪＋人工修 2 處、最終全套檢查 2 次。
4. **整條流程**：之後要擴充主題（例如加入「法術」頁），從 N1 討論重新進入，ingest 新來源後所有檢查重跑。

### 哪些地方需要檢查或重新生成？
| 檢查點 | 檢查什麼 | 失敗時退回哪裡 |
|---|---|---|
| N3 來源閘門 | 規則版本（2014／2024）、來源可信度、是否與 SRD 衝突 | N2 重找 |
| N6 lint_wiki | 連結存在、無孤兒頁、frontmatter、**含數字的行要有 [Sx]**、**數字要出現在被引用的 raw 筆記裡**、台灣用語、簡體字 | N5 重寫該頁 |
| N8 大綱檢查 | 討論時列的 8 個核心問題是否都有一張投影片 | N7；若 wiki 根本沒有該知識 → N2 |
| N10 check_slides | 張數、必要頁（封面／測驗／回顧／來源）、data-wiki 指到的頁存在、**投影片上每個數字都能在引用的 wiki 頁找到**、用語、外部資源 | 依錯誤類型分診 |
| N11 視覺檢查 | 內容溢出、壓到頁尾、互動功能、JS 錯誤、文字通不通順 | N9 |

### 為什麼這樣設計？
1. **Wiki 是唯一的知識來源**：簡報只能引用 wiki，wiki 只能引用 raw。兩段追溯形成「raw → wiki → 簡報」的證據鏈，任何一個數字都能一路查回原始來源（概念來自期末專案 Pocket DM 的「數字稽核」）。
2. **檢查越前面越便宜**：在 wiki 階段抓到錯，只要改一頁 markdown；等到簡報階段才發現，要改 wiki、改大綱、重生 HTML。
3. **程式檢查＋人工檢查並用**：程式擅長「每次都一樣嚴格」（數字、用語、連結），但看不出「文字不通順」或「清單雙重編號」，所以最後一關保留人眼。
4. **AI 的錯分兩種**：內容錯（亂補例子、用錯詞）和檢查器錯（誤判）。不分診就會為了讓檢查器閉嘴而亂改正確的內容，所以加了分診節點（見反思）。
