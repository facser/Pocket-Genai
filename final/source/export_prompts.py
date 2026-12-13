"""把 Pocket DM 遊戲裡給 Gemini 的提示詞整理成 PROMPTS.md，順便檢查前端與後端兩份是否一致。

提示詞有兩份：
  - backend/agents.py         Python 後端（選用，第 06–08 週的實作）
  - ../play/index.html        瀏覽器直連 Gemini（預設的玩法）
改了其中一份，執行這支程式就會在 PROMPTS.md 的「兩份的差異」列出還沒同步的行。

用法（在倉庫根目錄）：python final/source/export_prompts.py
需要：Python 3.10+、pydantic（backend/requirements.txt 已有）、Node.js（用來讀前端的 JavaScript 常數）
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "backend"))

from agents import NARRATOR_SYSTEM, PLANNER_SYSTEM, PlannerOutput  # noqa: E402


def browser_prompts() -> dict:
    """用 Node 執行前端從 SKILL_ABILITY 到 PLANNER_SCHEMA 的那一段常數，取回字串。"""
    html = (HERE.parent / "play" / "index.html").read_text(encoding="utf-8")
    start = html.index("const SKILL_ABILITY")
    end = html.index("function plannerPrompt")
    js = html[start:end] + "\nprocess.stdout.write(JSON.stringify({PLANNER_SYSTEM, NARRATOR_SYSTEM, PLANNER_SCHEMA}));"
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def planner_user_example() -> str:
    """後端 _planner_prompt 的欄位順序（前端 plannerPrompt 相同），用一個範例回合示意。"""
    from agents import DungeonMaster
    req = {
        "declaration": "這趟路很危險，你得多付一點",
        "selected_items": [],
        "history": ["你走進石丘旅店"],
        "character": {"name": "艾登", "level": 1, "hp": 12, "max_hp": 12,
                      "abilities": {"STR": 16, "DEX": 12, "CON": 14, "INT": 10, "WIS": 12, "CHA": 10},
                      "skill_proficiencies": ["運動", "察覺"], "tool_proficiencies": [],
                      "inventory": {"治療藥水": 1}},
        "scene": {"title": "石丘旅店", "mode": "EXPLORATION",
                  "node_text": "哈莉亞在吧台邊等你回覆。",
                  "look_text": "吧台後的托布倫、角落的哈莉亞",
                  "discoverables": ["托布倫", "哈莉亞・桑頓"],
                  "talking_to": "哈莉亞・桑頓",
                  "options": [{"action": "PERSUADE_REWARD", "label": "向哈莉亞爭取更好的報酬",
                               "check": {"ability": "CHA", "skill": "說服", "dc": 12}, "keywords": ["加價", "報酬"]}],
                  "enemies": []},
    }
    return DungeonMaster._planner_prompt(req)


def fence(text: str, lang: str = "") -> str:
    return f"```{lang}\n{text.rstrip()}\n```"


def diff(a: str, b: str, name: str) -> str:
    lines = list(difflib.unified_diff(a.splitlines(), b.splitlines(), "後端 agents.py", "前端 index.html", lineterm="", n=0))
    if not lines:
        return f"- {name}：兩份完全相同。"
    return f"- {name}：有差異（`-` 是後端、`+` 是前端）\n\n" + fence("\n".join(lines), "diff")


def main() -> None:
    js = browser_prompts()
    schema = json.dumps(PlannerOutput.model_json_schema(), ensure_ascii=False, indent=1)
    md = [
        "# Pocket DM 給 Gemini 的提示詞",
        "",
        "> 這份文件由 `final/source/export_prompts.py` 產生，不要手改。改提示詞請改程式碼，再重新執行。",
        "",
        "一回合會呼叫 Gemini 兩次（稽核沒過時三次），另外有一次規則檢索：",
        "",
        "| 步驟 | 系統提示詞 | 輸出 | 溫度 | 其他設定 |",
        "|---|---|---|---|---|",
        "| ① 規劃 Agent | `PLANNER_SYSTEM` | 結構化 JSON（`PlannerOutput`） | 0.2 | `responseSchema`；2.5 Flash 關閉思考（`thinkingBudget: 0`） |",
        "| ② 驗證層 | （不是提示詞，是程式） | 修正後的計畫 | — | `validate_plan`／`validatePlan`：DC 鎖回劇本、過濾道具、檢查戰鬥資源 |",
        "| ③ 規則檢索 | （不是提示詞） | 1–3 條規則摘要 | — | 前端：`gemini-embedding-001`（256 維）比對 28 條摘要，失敗改關鍵字；後端：EmbeddingGemma＋FAISS |",
        "| ④ 敘事 Agent | `NARRATOR_SYSTEM` | 2–4 句繁體中文 | 0.85 | 數字稽核不過就附上「稽核未通過」再寫一次，兩次不過改用模板 |",
        "",
        "攻擊回合（前端）只做規劃，不呼叫敘事：命中與否由回合引擎擲骰後才知道，敘事先寫會搶答。",
        "",
        "## ① 規劃 Agent",
        "",
        "### 系統提示詞（後端版）",
        "",
        fence(PLANNER_SYSTEM),
        "",
        "### 每回合的使用者訊息",
        "",
        "欄位順序前後端相同。「隱藏劇本條件」只給規劃 Agent 看，玩家畫面上沒有這些選項。下面是一個範例回合：",
        "",
        fence(planner_user_example()),
        "",
        "### 輸出格式（PlannerOutput 的 JSON Schema）",
        "",
        "後端用 pydantic 模型交給 Gemini 的 `response_schema`；前端把同樣的欄位寫成 `PLANNER_SCHEMA`。",
        "",
        fence(schema, "json"),
        "",
        "## ④ 敘事 Agent",
        "",
        "### 系統提示詞（後端版）",
        "",
        fence(NARRATOR_SYSTEM),
        "",
        "### 每回合的使用者訊息",
        "",
        "`請根據以下「工具結果」演繹這一刻的故事：` 後面接一份 JSON，內容只有程式算出來的事實：玩家宣告、場景、交談對象、"
        "戰鬥動作、每項檢定的骰點／加值／總和／DC／成敗、攻擊結果、HP 變化、執行的劇情代碼、最多 3 條規則摘要（各截 220 字）。",
        "",
        "### 稽核沒過時附加的訊息",
        "",
        fence("【稽核未通過】你的敘事出現了工具結果以外的數字 [...]，請重寫並移除這些數字。"),
        "",
        "稽核規則：敘事裡的每個數字都必須出現在工具結果或場景資料裡（0–3 例外，例如「兩隻哥布林」）。",
        "",
        "## 兩份的差異",
        "",
        "規劃第 9 條和敘事第 4 條刻意不同：後端查的是《玩家手冊》索引，前端只有自己改寫的規則摘要，所以不能叫模型說「依手冊」。除了這兩行，其他差異都應該同步掉。",
        "",
        diff(PLANNER_SYSTEM, js["PLANNER_SYSTEM"], "PLANNER_SYSTEM"),
        "",
        diff(NARRATOR_SYSTEM, js["NARRATOR_SYSTEM"], "NARRATOR_SYSTEM"),
        "",
        "## 沒有金鑰時",
        "",
        "瀏覽器模擬 Agent（`LocalAgent`）不用提示詞：用關鍵字對應劇本條件與戰鬥動作，敘事用模板。"
        "Gemini 額度用完、金鑰無效或回傳格式錯誤時，那一回合也會改用它。",
        "",
    ]
    out = HERE / "PROMPTS.md"
    out.write_text("\n".join(md), encoding="utf-8", newline="\n")
    print("ok", out)


if __name__ == "__main__":
    main()
