"""
Pocket DM — 兩階段 Multi-Agent 協作流程

  [玩家行動宣告]
        │
        ▼
  第一階段：規則裁判與檢定規劃 Agent (Planner)      → 結構化 JSON
        │
        ▼
  工具執行層：roll_dnd_checks / roll_attack / search_dnd_rules / update_character
        │
        ▼
  第二階段：資深地下城主敘事 Agent (Narrator)       → 繁體中文敘事
        │
        ▼
  數字稽核 (audit_narrative)：敘事中出現工具結果以外的數字 → 重寫一次，仍失敗則改用模板

沒有 GEMINI_API_KEY、或 API 呼叫失敗時，自動改用「本機模擬」規劃與模板敘事，
確保期末展示時不會因網路或額度問題中斷。

劇本條件是藏起來的：前端不再把劇情選項列成按鈕，scene.options 只交給規劃 Agent 比對，
敘事 Agent 不能把它們念給玩家聽。戰鬥中的標準動作（衝刺、撤離、閃避、回氣）
由 combat_action 交回前端的 5e 回合引擎執行，動作與附贈動作的消耗也在那裡扣。
"""
from __future__ import annotations

import json
import os
import random
import re
import time
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from tools import (
    ITEM_CATALOG,
    SKILLS,
    describe_catalog_for_prompt,
    normalize_skill,
    roll_attack,
    roll_dnd_checks,
    update_character,
)

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")


# ===========================================================================
# 結構化輸出 Schema（給 Gemini response_schema 使用）
# ===========================================================================
class PlannedCheck(BaseModel):
    label: str = Field(description="檢定的簡短名稱，例如「用盜賊工具撬開木柵門的鎖」")
    ability: str = Field(description="STR / DEX / CON / INT / WIS / CHA 其中之一")
    skill: str = Field(description="技能中文名，例如 隱匿、巧手、察覺、運動、說服；純屬性檢定填空字串")
    dc: int = Field(description="難度等級，5~30，通常 10/12/13/15")
    items: List[str] = Field(description="此檢定使用到的背包道具名稱，只能從背包挑")
    advantage: str = Field(description="none / advantage / disadvantage")
    advantage_reason: str = Field(description="優勢或劣勢的理由，沒有則空字串")
    on_fail_damage: str = Field(description="失敗時的傷害骰，例如 1d4；沒有則空字串，最多 2d6")


class PlannerOutput(BaseModel):
    intent_summary: str = Field(description="一句話總結玩家意圖")
    intent_type: str = Field(description="skill_check / attack / combat_action / use_item / story_choice / roleplay")
    checks: List[PlannedCheck] = Field(description="0~3 項需要擲骰的檢定")
    use_items: List[str] = Field(description="要直接使用的消耗品，例如 治療藥水")
    attack_target_id: str = Field(description="戰鬥中要攻擊的敵人 id；不攻擊則空字串")
    rule_queries: List[str] = Field(description="1~3 個用來檢索《玩家手冊》的中文關鍵字")
    story_action: str = Field(description="若玩家宣告符合某個隱藏劇本條件，填該條件的 action 代碼；否則空字串")
    story_action_requires_success: bool = Field(description="劇情推進是否需要所有檢定成功")
    combat_action: str = Field(description="戰鬥中的標準動作：dash / disengage / dodge / second_wind；不是則空字串")
    dm_notes: str = Field(description="給敘事 Agent 的裁判備註（例如 DC 理由）")


PLANNER_SYSTEM = """你是 D&D 5e 的「規則裁判與檢定規劃 Agent」。你的工作不是說故事，而是把玩家的自然語言行動宣告，拆解成可被程式執行的結構化指令。

【裁判原則】
1. 只有「結果不確定且失敗有意義」的行動才需要檢定；喝藥水、走路、閒聊不用擲骰。
2. 每次最多 1~3 項檢定。複合行動（例如「撬鎖並喝藥水」）要拆開：撬鎖是檢定，喝藥水放在 use_items。
3. DC 參考：簡單 10、中等 12~13、困難 15、非常困難 20。若劇本條件附有 check（技能與 DC），玩家宣告符合該條件時必須沿用該 DC 與技能。
4. 道具只能從背包清單挑選，填進 items 或 use_items。你不能自己決定加值，加值由程式依道具目錄計算。
5. 若檢定失敗會受傷（例如攀爬摔落、觸發機關），在 on_fail_damage 填 1d4 或 1d6，最多 2d6。
6. 戰鬥中（mode=COMBAT）玩家要揮劍攻擊時：intent_type=attack，attack_target_id 填敵人 id（沒指定就用目前鎖定目標），checks 留空。非戰鬥不可攻擊。
7. 【隱藏劇本條件】玩家看不到這份清單，只能靠觀察、交談和自己的描述去觸發。story_action 只能填清單裡的 action 代碼或空字串：
   - 玩家的描述在意思上確實做到了該條件（不必用同樣的字）才填，例如「這趟很危險，加點錢吧」符合「向哈莉亞爭取更好的報酬」。
   - 只是好奇、方向對但還沒做到、或對象不對（例如跟托布倫講價）時填空字串，交給敘事 Agent 用場景描寫回應。
   - 【交談對象】有值時，玩家這句話是對那個人說的；只考慮跟那個人有關的條件。
8. 戰鬥中玩家想衝刺、撤離（脫離接戰不吃借機攻擊）、閃避（全力防禦）或回氣（戰士的附贈動作）時：intent_type=combat_action，combat_action 填 dash / disengage / dodge / second_wind，checks 留空。
   【戰鬥資源】裡沒有剩餘的動作就不能選 dash/disengage/dodge/攻擊/喝藥水；附贈動作用完或回氣已用過就不能選 second_wind。
9. rule_queries 寫 1~3 個中文關鍵字，用來檢索《玩家手冊》（例如「盜賊工具 開鎖」「治療藥水」「優勢 劣勢」「借機攻擊」）。
10. 你不能決定檢定結果，也不能宣告成功或失敗。

技能對照：""" + "、".join(f"{k}({v['ability']})" for k, v in SKILLS.items())

NARRATOR_SYSTEM = """你是一位經驗豐富、說故事很生動的 D&D 5e 地下城主，正在用台灣習慣的繁體中文帶一位新手玩家跑《失落的凡戴爾礦坑》第一章〈哥布林之箭〉：凡達林鎮的石丘旅店 → 三豬小徑的哥布林伏擊 → 克拉格莫藏身洞與熊地精首領克拉格。

【鐵則】
1. 骰點、加值、DC、傷害、HP 全部以「工具結果」為準，絕對不能改寫、捏造或自行加減任何數字。
2. 檢定成功就寫成功的畫面，失敗就寫失敗的後果，不可以反轉結果；一律不要寫出工具結果裡沒有的數字。
3. 不可以發明新的戰利品、敵人或 HP 變化；劇情推進只能依照「已執行的劇情選項」。
4. 若有規則片段，可自然地融入一句說明（例如「依手冊，撬棍讓你的力量檢定具有優勢」），不要整段照抄。
5. 長度 2~4 句、120~200 字，第二人稱「你」，結尾可用一句話引導玩家下一步。
6. 使用台灣用語（例如：資訊、品質、程式、透過），不要使用中國大陸用語。
7. 這是非官方的同人改編：可以使用模組裡的人名與地名，但一律用自己的話描寫，不要照抄官方模組的朗讀文字。
8. 這是一場要靠玩家自己發現的冒險：不要列出可以做的選項，不要說出 DC，也不要洩漏玩家還沒發現的東西（伏兵、陷阱、誓詞）。
   沒有觸發劇情時，用一句環境或人物的細節回應玩家的行動，讓有心的玩家看得出下一步可以往哪裡找。
9. 「交談對象」有值時，用那個角色的口吻回話（可以直接引用對方的台詞），回應玩家剛剛說的話。
只輸出敘事本文，不要加標題、列表或 Markdown。"""


# ===========================================================================
# LLM 包裝（Google Gemini）
# ===========================================================================
class GeminiLLM:
    def __init__(self, api_key: str, model: str = DEFAULT_MODEL):
        from google import genai
        from google.genai import types

        self.types = types
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def _config(self, system: str, temperature: float, **extra):
        types = self.types
        kwargs = dict(system_instruction=system, temperature=temperature, **extra)
        try:  # gemini-2.5-flash 可關閉思考以加快回應；不支援的版本就略過
            kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
            return types.GenerateContentConfig(**kwargs)
        except Exception:  # noqa: BLE001
            kwargs.pop("thinking_config", None)
            return types.GenerateContentConfig(**kwargs)

    def generate_json(self, system: str, user: str, schema) -> Dict[str, Any]:
        cfg = self._config(system, 0.2, response_mime_type="application/json", response_schema=schema)
        resp = self.client.models.generate_content(model=self.model, contents=user, config=cfg)
        parsed = getattr(resp, "parsed", None)
        if parsed is not None:
            return parsed.model_dump() if hasattr(parsed, "model_dump") else dict(parsed)
        return json.loads(resp.text)

    def generate_text(self, system: str, user: str) -> str:
        cfg = self._config(system, 0.85)
        resp = self.client.models.generate_content(model=self.model, contents=user, config=cfg)
        return (resp.text or "").strip()


# ===========================================================================
# 本機模擬規劃器（無 API Key 時的備援，也用於單元測試）
# ===========================================================================
MOCK_RULES = [
    # (關鍵字, 標籤, 屬性, 技能, DC, 相關道具, 失敗傷害)
    (("撬鎖", "開鎖", "撬開鎖", "盜賊工具", "鎖頭", "門鎖"), "用盜賊工具撬開鎖具", "DEX", "巧手", 13, ["盜賊工具"], ""),
    (("推開", "撞開", "抬起", "搬開", "撬開", "扳開", "頂開"), "使勁推動沉重的障礙", "STR", "運動", 12, ["撬棍"], ""),
    (("爬", "攀", "跳過", "垂降"), "攀爬或跳躍", "STR", "運動", 12, ["麻繩"], "1d4"),
    (("潛行", "偷偷", "悄悄", "躲", "暗殺", "摸過去", "繞到"), "壓低身形悄悄移動", "DEX", "隱匿", 12, [], ""),
    (("聽", "聆聽", "觀察", "察看", "埋伏", "四周", "環顧", "看看", "注意"), "警戒四周的動靜", "WIS", "察覺", 12, ["火把"], ""),
    (("檢查", "調查", "研究", "機關", "陷阱", "搜查", "屍體"), "仔細調查可疑之處", "INT", "調查", 12, ["火把"], ""),
    (("說服", "談判", "報酬", "拜託", "交涉", "議價", "加價"), "以誠意說服對方", "CHA", "說服", 12, [], ""),
    (("威嚇", "恐嚇", "嚇唬", "逼問"), "以氣勢威嚇對方", "CHA", "威嚇", 12, [], ""),
    (("打聽", "傳聞", "回想", "歷史", "銘文", "傳說"), "回想或打聽相關傳說", "INT", "歷史", 10, [], ""),
    (("包紮", "急救", "穩定傷勢"), "替傷口急救包紮", "WIS", "醫藥", 10, [], ""),
]
ATTACK_WORDS = ("攻擊", "砍", "斬", "揮劍", "刺", "劈", "打", "殺")
# 5e 標準動作（SRD 5.1）：前端回合引擎負責扣動作／附贈動作
COMBAT_ACTIONS = {
    "second_wind": (("回氣", "喘口氣", "調整呼吸", "second wind"), "bonus"),
    "disengage": (("撤離", "脫離", "撤退", "退開", "抽身"), "action"),
    "dodge": (("閃避", "全力防禦", "專心防禦", "躲開攻擊"), "action"),
    "dash": (("衝刺", "狂奔", "全速", "跑過去"), "action"),
}
COMBAT_ACTION_NAMES = {"dash": "衝刺", "disengage": "撤離", "dodge": "閃避", "second_wind": "回氣"}
COMBAT_ACTION_TEXT = {
    "dash": "你放棄出手，全速衝過戰場。",
    "disengage": "你舉盾護住身側，一步步退出敵人的攻擊範圍。",
    "dodge": "你壓低重心、盾牌護在身前，專心閃避接下來的攻擊。",
    "second_wind": "你咬緊牙關深吸一口氣，戰士的韌性讓傷口不再那麼痛。",
}


def combat_action_allowed(action: str, res: Dict[str, Any]) -> bool:
    if action not in COMBAT_ACTIONS:
        return False
    cost = COMBAT_ACTIONS[action][1]
    if cost == "bonus":
        return res.get("bonus", 1) > 0 and res.get("second_wind_available", True)
    return res.get("action", 1) > 0
POTION_WORDS = ("藥水", "治療", "喝", "飲用")


def _bigram_score(a: str, b: str) -> float:
    def grams(t):
        t = re.sub(r"[\s\[\]（）()0-9.:：、，,。!！?？\-]", "", str(t))
        return {t[i:i + 2] for i in range(len(t) - 1)}
    ga, gb = grams(a), grams(b)
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / max(1, min(len(ga), len(gb)))


def clean_label(label: str) -> str:
    """把「🔍 [感知檢定] 聆聽木柵門後的動靜 (DC 11)」整理成「聆聽木柵門後的動靜」。"""
    s = re.sub(r"\[.*?\]|\(DC.*?\)|（DC.*?）", "", str(label))
    s = re.sub(r"^[^\u4e00-\u9fffA-Za-z]+", "", s)
    return s.strip() or "劇情檢定"


def mock_plan(req: Dict[str, Any]) -> Dict[str, Any]:
    text = req.get("declaration", "")
    scene = req.get("scene", {})
    char = req.get("character", {})
    inv = char.get("inventory", {})
    selected = set(req.get("selected_items", []))
    mode = scene.get("mode", "EXPLORATION")

    plan = {
        "intent_summary": text[:40],
        "intent_type": "roleplay",
        "checks": [],
        "use_items": [],
        "attack_target_id": "",
        "rule_queries": [],
        "story_action": "",
        "story_action_requires_success": True,
        "combat_action": "",
        "dm_notes": "本機模擬規劃器（關鍵字規則）",
    }

    # 1) 劇情選項比對
    best, best_score = None, 0.0
    for opt in scene.get("options", []):
        kws = opt.get("keywords", [])
        score = max([_bigram_score(text, opt.get("label", ""))] + [1.0 for k in kws if k and k in text])
        if score > best_score:
            best, best_score = opt, score
    if best and best_score >= 0.5:
        plan["story_action"] = best["action"]
        plan["intent_type"] = "story_choice"
        chk = best.get("check")
        if chk:
            plan["checks"].append({
                "label": clean_label(best.get("label", "劇情檢定")),
                "ability": chk.get("ability", "DEX"), "skill": chk.get("skill", ""),
                "dc": chk.get("dc", 12), "items": [], "advantage": "none",
                "advantage_reason": "", "on_fail_damage": "",
            })

    # 2) 戰鬥：標準動作優先於攻擊（「撤離」不是攻擊）
    if mode == "COMBAT":
        for code, (kws, _) in COMBAT_ACTIONS.items():
            if any(k in text for k in kws):
                plan["intent_type"] = "combat_action"
                plan["combat_action"] = code
                plan["rule_queries"].append({"dash": "衝刺", "disengage": "撤離 借機攻擊", "dodge": "閃避", "second_wind": "回氣"}[code])
                break
    if mode == "COMBAT" and plan["intent_type"] != "combat_action" and any(w in text for w in ATTACK_WORDS):
        plan["intent_type"] = "attack"
        plan["attack_target_id"] = scene.get("selected_target_id", "")
        plan["rule_queries"].append("攻擊檢定 命中")

    # 3) 技能檢定（劇情選項已帶檢定就不重複）
    if not plan["checks"] and plan["intent_type"] not in ("attack", "combat_action"):
        # 依連接詞切成子句，每個子句最多對應一項檢定（複合行動拆解）
        clauses = [c for c in re.split(r"並且|並|然後|接著|再來|再|，|,|。|；", text) if c.strip()]
        used_skills = set()
        for clause in clauses:
            for kws, label, ab, skill, dc, items, dmg in MOCK_RULES:
                if skill in used_skills or not any(k in clause for k in kws):
                    continue
                use = [i for i in items if (i in selected or i in clause) and inv.get(i, 0) > 0]
                if skill == "巧手" and inv.get("盜賊工具", 0) > 0:
                    use = ["盜賊工具"]
                plan["checks"].append({
                    "label": label, "ability": ab, "skill": skill, "dc": dc, "items": use,
                    "advantage": "none", "advantage_reason": "", "on_fail_damage": dmg,
                })
                used_skills.add(skill)
                break
            if len(plan["checks"]) >= 3:
                break
        if plan["checks"] and plan["intent_type"] == "roleplay":
            plan["intent_type"] = "skill_check"

    # 4) 道具
    if any(w in text for w in POTION_WORDS) or "治療藥水" in selected:
        if inv.get("治療藥水", 0) > 0:
            plan["use_items"].append("治療藥水")
            plan["rule_queries"].append("治療藥水")
            if plan["intent_type"] == "roleplay":
                plan["intent_type"] = "use_item"

    for c in plan["checks"]:
        plan["rule_queries"].append(f"{c['skill'] or c['ability']} 檢定")
        for it in c["items"]:
            plan["rule_queries"].append(it)
    plan["rule_queries"] = list(dict.fromkeys(plan["rule_queries"]))[:3]
    return plan


# ===========================================================================
# 模板敘事（備援）
# ===========================================================================
def template_narrative(facts: Dict[str, Any], rng: random.Random) -> str:
    out: List[str] = []
    for c in facts.get("checks", []):
        lab = clean_label(c["label"])
        adv = ""
        if c.get("mode") == "advantage" and c.get("advantage_sources"):
            adv = f"{'、'.join(c['advantage_sources'])}讓你更有把握，"
        if c["success"]:
            out.append(rng.choice([
                f"你全神貫注地{lab}，{adv}擲出 {c['total']}——成功了！",
                f"你沉著地{lab}，{adv}擲出 {c['total']}，一切比預想中順利。",
            ]))
        else:
            out.append(rng.choice([
                f"你試著{lab}，卻在關鍵時刻失手（擲出 {c['total']}）。",
                f"你努力{lab}，可惜擲出的 {c['total']} 還不夠。",
            ]))
    for ev in facts.get("state_events", []):
        if ev["type"] == "heal":
            out.append(f"你拔開瓶塞把治療藥水一飲而盡，溫暖的魔力流過全身，恢復了 {ev['amount']} 點生命值。")
        elif ev["type"] == "damage":
            out.append(f"{ev['source']}讓你吃了點苦頭，受到 {ev['amount']} 點傷害。")
    atk = facts.get("attack")
    if atk:
        if atk.get("status") == "out_of_range":
            out.append(atk["message"])
        elif atk.get("hit"):
            crit = "這一劍正中要害！" if atk.get("crit") else ""
            out.append(f"你的長劍劃出一道寒光，命中了{atk['target']}！{crit}造成 {atk['damage']} 點傷害。"
                       + ("牠應聲倒地。" if atk.get("target_defeated") else ""))
        else:
            out.append(f"{atk['target']}狼狽地側身閃開，你的劍刃只劃破了空氣。")
    ca = facts.get("combat_action")
    if ca:
        out.append(COMBAT_ACTION_TEXT.get(ca, ""))
    story = facts.get("story")
    if story and story.get("execute"):
        pass  # 劇情原文由前端顯示；不把隱藏條件的名稱念出來
    elif story and story.get("code") and not story.get("execute"):
        out.append("這條路暫時走不通，你得先解決眼前的問題。")
    if not out:
        who = facts.get("talking_to")
        out.append(f"{who}聽完，沒有多說什麼。也許換個說法，或提出更具體的條件？" if who
                   else "你仔細打量四周，沒有發現什麼特別的。說得再具體一些，例如你想用哪個道具、對誰做什麼？")
    return "".join(out)


NUM_RE = re.compile(r"-?\d+")


def audit_narrative(narrative: str, facts_blob: str) -> Dict[str, Any]:
    allowed = set(NUM_RE.findall(facts_blob)) | {str(i) for i in range(0, 4)}
    found = NUM_RE.findall(narrative)
    unknown = sorted({n for n in found if n not in allowed and n.lstrip("-") not in allowed})
    return {"ok": not unknown, "unknown_numbers": unknown}


# ===========================================================================
# 主流程
# ===========================================================================
class DungeonMaster:
    def __init__(self, retriever, llm: Optional[GeminiLLM] = None):
        self.retriever = retriever
        self.llm = llm

    # --------------------------------------------------------------- 第一階段
    def plan(self, req: Dict[str, Any]) -> (Dict[str, Any], str):
        if self.llm:
            try:
                raw = self.llm.generate_json(PLANNER_SYSTEM, self._planner_prompt(req), PlannerOutput)
                return raw, "gemini"
            except Exception as exc:  # noqa: BLE001
                print(f"[Planner] Gemini 失敗，改用本機模擬：{exc}")
                return mock_plan(req), f"mock（Gemini 錯誤：{type(exc).__name__}）"
        return mock_plan(req), "mock"

    @staticmethod
    def _planner_prompt(req: Dict[str, Any]) -> str:
        scene = req.get("scene", {})
        char = req.get("character", {})
        options = [
            {k: o.get(k) for k in ("action", "label", "check", "keywords") if o.get(k)}
            for o in scene.get("options", [])
        ]
        enemies = [
            {k: e.get(k) for k in ("id", "name", "hp", "ac", "distance", "in_melee_range")}
            for e in scene.get("enemies", [])
        ]
        res = scene.get("combat_resources") or {}
        return "\n".join([
            f"【場景】{scene.get('title', '')}｜模式：{scene.get('mode', 'EXPLORATION')}",
            f"【目前情境】{scene.get('node_text', '')}",
            f"【玩家看得到的東西】{scene.get('look_text', '')}｜可互動：{json.dumps(scene.get('discoverables', []), ensure_ascii=False)}",
            f"【交談對象】{scene.get('talking_to') or '（無）'}",
            f"【隱藏劇本條件（玩家看不到）】{json.dumps(options, ensure_ascii=False)}",
            f"【戰鬥資源】{json.dumps(res, ensure_ascii=False) if scene.get('mode') == 'COMBAT' else '（非戰鬥）'}",
            f"【敵人】{json.dumps(enemies, ensure_ascii=False)}｜目前鎖定：{scene.get('selected_target_id', '')}",
            f"【角色】{char.get('name')} Lv{char.get('level', 1)} HP {char.get('hp')}/{char.get('max_hp')}，"
            f"屬性 {json.dumps(char.get('abilities', {}), ensure_ascii=False)}，"
            f"熟練技能 {char.get('skill_proficiencies', [])}，工具熟練 {char.get('tool_proficiencies', [])}",
            f"【背包】\n{describe_catalog_for_prompt(char.get('inventory', {}))}",
            f"【玩家勾選要使用的道具】{req.get('selected_items', [])}",
            f"【最近劇情】{' / '.join(req.get('history', [])[-4:])}",
            f"【玩家行動宣告】{req.get('declaration', '')}",
        ])

    # --------------------------------------------------------------- 驗證
    @staticmethod
    def validate_plan(plan: Dict[str, Any], req: Dict[str, Any]) -> Dict[str, Any]:
        scene = req.get("scene", {})
        inv = req.get("character", {}).get("inventory", {})
        options = {o["action"]: o for o in scene.get("options", []) if o.get("action")}
        p = {
            "intent_summary": str(plan.get("intent_summary", "")),
            "intent_type": str(plan.get("intent_type", "roleplay")),
            "checks": [dict(c) for c in (plan.get("checks") or [])[:3]],  # 複製，不改動原始提案
            "use_items": [i for i in (plan.get("use_items") or [])
                          if ITEM_CATALOG.get(i, {}).get("kind") == "consumable" and inv.get(i, 0) > 0],
            "attack_target_id": str(plan.get("attack_target_id") or ""),
            "rule_queries": [str(q) for q in (plan.get("rule_queries") or []) if str(q).strip()][:3],
            "story_action": str(plan.get("story_action") or ""),
            "story_action_requires_success": bool(plan.get("story_action_requires_success", True)),
            "combat_action": str(plan.get("combat_action") or ""),
            "dm_notes": str(plan.get("dm_notes", "")),
            "corrections": [],
        }
        dropped = [i for i in (plan.get("use_items") or []) if i not in p["use_items"]]
        if dropped:
            p["corrections"].append("移除不能使用的道具：" + "、".join(map(str, dropped)))
        if p["story_action"] and p["story_action"] not in options:
            p["corrections"].append(f"劇情代碼 {p['story_action']} 不在選項中，已忽略")
            p["story_action"] = ""
        # 劇情選項自帶檢定 → 強制沿用劇本 DC 與技能（避免 LLM 自行改 DC）
        opt = options.get(p["story_action"])
        if opt and opt.get("check"):
            chk = opt["check"]
            skill = normalize_skill(chk.get("skill"))
            match = next((c for c in p["checks"] if normalize_skill(c.get("skill")) == skill), None)
            if match is None:
                match = {"label": opt.get("label", "劇情檢定"), "items": [], "advantage": "none",
                         "advantage_reason": "", "on_fail_damage": ""}
                p["corrections"].append("劇情選項需要檢定，已自動補上")
            if int(match.get("dc", chk.get("dc", 12)) or 0) != int(chk.get("dc", 12)):
                p["corrections"].append(f"DC 依劇本修正為 {chk.get('dc')}")
            match.update({"ability": chk.get("ability"), "skill": skill, "dc": chk.get("dc", 12)})
            if chk.get("advantage") in ("advantage", "disadvantage"):
                match.update({"advantage": chk["advantage"], "advantage_reason": chk.get("advantage_reason", "")})
            p["checks"] = [match] + [c for c in p["checks"] if c is not match][:2]
        # 標準動作：只在戰鬥中、而且資源還夠時有效
        res = scene.get("combat_resources") or {}
        if p["combat_action"]:
            if scene.get("mode") != "COMBAT":
                p["corrections"].append("非戰鬥狀態，戰鬥動作已忽略")
                p["combat_action"] = ""
            elif not combat_action_allowed(p["combat_action"], res):
                cost = COMBAT_ACTIONS.get(p["combat_action"], ((), "action"))[1]
                p["corrections"].append(f"{COMBAT_ACTION_NAMES.get(p['combat_action'], p['combat_action'])}需要{'附贈動作（回氣每次短休一次）' if cost == 'bonus' else '動作'}，本回合已經沒有了")
                p["combat_action"] = ""
            else:
                p["intent_type"] = "combat_action"
                p["checks"], p["attack_target_id"] = [], ""
        if p["intent_type"] == "combat_action" and not p["combat_action"]:
            p["intent_type"] = "roleplay"
        if scene.get("mode") == "COMBAT" and res and res.get("action", 1) <= 0:
            if p["intent_type"] == "attack" or p["use_items"] or p["checks"]:
                p["corrections"].append("本回合的動作已用完：攻擊、喝藥水與檢定都要等下一回合")
            p["use_items"], p["checks"] = [], []
            if p["intent_type"] == "attack":
                p["intent_type"], p["attack_target_id"] = "roleplay", ""
        # 攻擊只在戰鬥中有效
        if scene.get("mode") != "COMBAT":
            if p["attack_target_id"] or p["intent_type"] == "attack":
                p["corrections"].append("非戰鬥狀態，攻擊意圖已忽略")
            p["attack_target_id"] = ""
            if p["intent_type"] == "attack":
                p["intent_type"] = "roleplay"
        elif p["intent_type"] == "attack":
            ids = {e.get("id") for e in scene.get("enemies", [])}
            if p["attack_target_id"] not in ids:
                p["attack_target_id"] = scene.get("selected_target_id") or next(iter(ids), "")
            p["checks"] = []
        # 道具過濾；只有身體上的冒險（力量／敏捷／體質）失敗才會受傷，劇本條件的後果由劇本處理
        for i, c in enumerate(p["checks"]):
            c["items"] = [it for it in (c.get("items") or []) if it in ITEM_CATALOG]
            if c.get("ability") not in ("STR", "DEX", "CON") or (opt and opt.get("check") and i == 0):
                c["on_fail_damage"] = ""
        return p

    # --------------------------------------------------------------- 工具執行
    def execute_tools(self, plan: Dict[str, Any], req: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
        char = req.get("character", {})
        scene = req.get("scene", {})
        t0 = time.time()
        checks = roll_dnd_checks(plan["checks"], char, rng)

        damage_events = [
            {"source": f"{c['label']}失敗", "dice": c["on_fail_damage"]}
            for c in checks if not c["success"] and c.get("on_fail_damage")
        ]
        state = update_character(char, plan["use_items"], damage_events, rng)

        attack = None
        if plan["intent_type"] == "attack" and plan["attack_target_id"]:
            target = next((e for e in scene.get("enemies", []) if e.get("id") == plan["attack_target_id"]), None)
            attack = roll_attack(state["character"], target, rng)

        queries = list(plan["rule_queries"])
        if not queries:
            queries = [f"{c['skill'] or c['ability_name']} 檢定" for c in checks] or ["屬性檢定"]
        rules = self.retriever.search(queries, k=2) if self.retriever else []

        story = None
        if plan["story_action"]:
            opt = next(o for o in scene.get("options", []) if o.get("action") == plan["story_action"])
            if opt.get("check"):
                execute = True  # 前端劇本會依骰點結果自行分支（成功/失敗都有劇情）
            else:
                execute = (not plan["story_action_requires_success"]) or all(c["success"] for c in checks)
            story = {
                "code": plan["story_action"],
                "label": opt.get("label", ""),
                "execute": execute and state["character"].get("hp", 1) > 0,
                "preroll": checks[0] if (opt.get("check") and checks) else None,
            }
        return {
            "checks": checks,
            "attack": attack,
            "state_events": state["events"],
            "character": state["character"],
            "rules": rules,
            "story": story,
            "combat_action": plan.get("combat_action", ""),
            "tool_ms": int((time.time() - t0) * 1000),
        }

    # --------------------------------------------------------------- 第二階段
    def narrate(self, req: Dict[str, Any], plan: Dict[str, Any], results: Dict[str, Any], rng: random.Random):
        facts = {
            "declaration": req.get("declaration", ""),
            "scene": req.get("scene", {}).get("title", ""),
            "situation": req.get("scene", {}).get("node_text", ""),
            "talking_to": req.get("scene", {}).get("talking_to", ""),
            "combat_action": results.get("combat_action", ""),
            "dm_notes": plan.get("dm_notes", ""),
            "checks": [
                {k: c[k] for k in ("label", "skill", "ability_name", "mode", "advantage_sources", "kept", "modifier", "total", "dc", "success", "natural", "notes")}
                for c in results["checks"]
            ],
            "attack": results["attack"],
            "state_events": results["state_events"],
            "hp_now": results["character"].get("hp"),
            "hp_max": results["character"].get("max_hp"),
            "story": results["story"] and {k: results["story"][k] for k in ("code", "label", "execute")},
            "rules": [{"source": r["source"], "text": r["text"][:220]} for r in results["rules"][:3]],
        }
        facts_blob = json.dumps(facts, ensure_ascii=False) + json.dumps(req.get("scene", {}), ensure_ascii=False)

        if not self.llm:
            text = template_narrative(facts, rng)
            return text, "template", audit_narrative(text, facts_blob)

        user = "請根據以下「工具結果」演繹這一刻的故事：\n" + json.dumps(facts, ensure_ascii=False, indent=1)
        try:
            for attempt in range(2):
                text = self.llm.generate_text(NARRATOR_SYSTEM, user)
                audit = audit_narrative(text, facts_blob)
                if audit["ok"]:
                    return text, "gemini" if attempt == 0 else "gemini（稽核後重寫）", audit
                user += f"\n\n【稽核未通過】你的敘事出現了工具結果以外的數字 {audit['unknown_numbers']}，請重寫並移除這些數字。"
            text = template_narrative(facts, rng)
            return text, "template（稽核兩次未過）", audit_narrative(text, facts_blob)
        except Exception as exc:  # noqa: BLE001
            print(f"[Narrator] Gemini 失敗，改用模板：{exc}")
            text = template_narrative(facts, rng)
            return text, f"template（Gemini 錯誤：{type(exc).__name__}）", audit_narrative(text, facts_blob)

    # --------------------------------------------------------------- 一回合
    def run_turn(self, req: Dict[str, Any]) -> Dict[str, Any]:
        t_start = time.time()
        seed = req.get("seed")
        rng = random.Random(seed) if seed is not None else random.Random()

        raw_plan, planner_engine = self.plan(req)
        t_plan = time.time()
        plan = self.validate_plan(raw_plan, req)
        results = self.execute_tools(plan, req, rng)
        t_tools = time.time()
        narrative, narrator_engine, audit = self.narrate(req, plan, results, rng)
        t_end = time.time()

        return {
            "ok": True,
            "engine": {
                "planner": planner_engine,
                "narrator": narrator_engine,
                "rag": self.retriever.status()["mode"] if self.retriever else "none",
                "model": self.llm.model if self.llm else None,
            },
            "plan": plan,
            "raw_plan": raw_plan,
            **results,
            "narrative": narrative,
            "audit": audit,
            "timings_ms": {
                "planner": int((t_plan - t_start) * 1000),
                "tools": int((t_tools - t_plan) * 1000),
                "narrator": int((t_end - t_tools) * 1000),
                "total": int((t_end - t_start) * 1000),
            },
        }
