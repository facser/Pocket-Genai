"""
Gradio 偵錯台：不開 3D 前端也能直接測試「規劃 → 工具 → 敘事」三段流程，
方便在 Colab 上展示 Agent 的中間結果（延續第八週作業的 Gradio 介面）。
"""
from __future__ import annotations

import json

import gradio as gr

DEFAULT_CHARACTER = {
    "name": "艾登・瓦倫", "level": 1, "hp": 9, "max_hp": 12, "ac": 16,
    "abilities": {"STR": 16, "DEX": 14, "CON": 14, "INT": 10, "WIS": 12, "CHA": 10},
    "proficiency_bonus": 2,
    "skill_proficiencies": ["運動", "察覺", "威嚇", "求生"],
    "tool_proficiencies": [],
    "inventory": {"治療藥水": 1, "盜賊工具": 1, "撬棍": 1, "火把": 3, "麻繩": 1},
    "weapon": {"name": "長劍", "dice": "1d8", "magic": 0},
}

SCENE_PRESETS = {
    "木柵門（場景 3B 入口）": {
        "id": "scene_b", "title": "克拉格的巢穴・木柵門", "mode": "EXPLORATION",
        "node_text": "哥布林用木樁和破推車搭了一道歪斜的木柵門，門縫透出火光，門後有個低沉的嗓音正在咆哮。",
        "options": [
            {"action": "PUSH_OPEN_GATE", "label": "推開木柵門進入巢穴", "keywords": ["推開木柵", "推門", "撬開", "木柵門"]},
            {"action": "LISTEN_AT_GATE", "label": "[感知・察覺] 聆聽木柵門後的動靜 (DC 11)",
             "check": {"ability": "WIS", "skill": "察覺", "dc": 11}, "keywords": ["聽", "聆聽", "動靜"]},
        ],
        "enemies": [],
    },
    "洞口哨兵（場景 3A 戰鬥）": {
        "id": "scene_a", "title": "克拉格莫藏身洞・洞口", "mode": "COMBAT", "selected_target_id": "goblin_1",
        "node_text": "火堆旁的兩隻哥布林哨兵丟下烤肉，拔出彎刀朝你衝來！",
        "options": [],
        "enemies": [
            {"id": "goblin_1", "name": "克拉格莫哨兵 A", "hp": 7, "ac": 12, "distance": 1, "in_melee_range": True},
            {"id": "goblin_2", "name": "克拉格莫哨兵 B", "hp": 7, "ac": 12, "distance": 3, "in_melee_range": False},
        ],
    },
}


def build_console(dm):
    def run(declaration, items, preset, seed):
        req = {
            "declaration": declaration,
            "selected_items": items or [],
            "character": DEFAULT_CHARACTER,
            "scene": SCENE_PRESETS[preset],
            "history": [],
            "seed": int(seed) if seed not in (None, "") else None,
        }
        res = dm.run_turn(req)
        dice = "\n".join(f"- **{c['label']}**：{c['formula']} → {'✅ 成功' if c['success'] else '❌ 失敗'}"
                         for c in res["checks"]) or "（本回合沒有檢定）"
        if res.get("attack"):
            a = res["attack"]
            dice += f"\n- **攻擊**：{a.get('formula', a.get('message'))} {a.get('damage_formula', '')}"
        for ev in res["state_events"]:
            dice += f"\n- {ev['text']}"
        rules = "\n\n".join(f"**{r['source']}**（{r['engine']}）\n> {r['text'][:200]}" for r in res["rules"])
        head = f"`規劃：{res['engine']['planner']}｜敘事：{res['engine']['narrator']}｜RAG：{res['engine']['rag']}｜{res['timings_ms']['total']} ms`"
        return (f"{head}\n\n{res['narrative']}", dice, rules or "（無）",
                json.dumps(res["plan"], ensure_ascii=False, indent=2))

    with gr.Blocks(title="Pocket DM 偵錯台") as demo:
        gr.Markdown("## 🎲 Pocket DM 偵錯台：規劃 Agent → Python 工具 → 敘事 Agent")
        with gr.Row():
            with gr.Column(scale=3):
                decl = gr.Textbox(label="玩家行動宣告", value="我用撬棍撬開木柵門，然後喝下治療藥水", lines=2)
                items = gr.CheckboxGroup(list(DEFAULT_CHARACTER["inventory"].keys()), label="準備使用的道具")
            with gr.Column(scale=2):
                preset = gr.Dropdown(list(SCENE_PRESETS.keys()), value=list(SCENE_PRESETS.keys())[0], label="場景預設")
                seed = gr.Number(label="亂數種子（留空 = 真亂數）", value=None, precision=0)
                btn = gr.Button("送出行動", variant="primary")
        narrative = gr.Markdown(label="DM 敘事")
        with gr.Row():
            dice = gr.Markdown(label="擲骰與狀態")
            rules = gr.Markdown(label="規則依據")
        plan = gr.Code(label="規劃 Agent 結構化 JSON", language="json")
        btn.click(run, [decl, items, preset, seed], [narrative, dice, rules, plan])
    return demo
