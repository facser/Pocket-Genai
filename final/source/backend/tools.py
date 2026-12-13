"""
Pocket DM — Python 確定性工具箱 (Tool Use Layer)

所有「會影響遊戲結果」的運算都在這裡完成，LLM 只負責「規劃要做什麼」與「敘事」：
  - roll_dnd_checks   : 1d20 + 屬性調整值 + 熟練加值 + 道具效果 vs DC
  - roll_attack       : 近戰攻擊檢定與傷害擲骰（含暴擊）
  - update_character  : 使用道具、承受傷害、更新 HP / 背包

設計原則：
  1. LLM 只能「選擇」要用哪個道具、哪個技能，不能「發明」加值；
     加值一律由 ITEM_CATALOG 與 SKILLS 表決定。
  2. 所有亂數都經過 rng 參數，測試時可注入固定種子。
  3. 函式只吃 dict、回傳 dict，方便直接序列化成 JSON 回傳前端。
"""
from __future__ import annotations

import copy
import random
import re
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# DND 5e 基本資料表
# ---------------------------------------------------------------------------
ABILITY_NAMES = {
    "STR": "力量",
    "DEX": "敏捷",
    "CON": "體質",
    "INT": "智力",
    "WIS": "感知",
    "CHA": "魅力",
}

# 技能 → 對應屬性（台灣玩家常用譯名，括號內附英文方便對照手冊）
SKILLS: Dict[str, Dict[str, str]] = {
    "運動": {"ability": "STR", "en": "Athletics"},
    "特技": {"ability": "DEX", "en": "Acrobatics"},
    "巧手": {"ability": "DEX", "en": "Sleight of Hand"},
    "隱匿": {"ability": "DEX", "en": "Stealth"},
    "奧秘": {"ability": "INT", "en": "Arcana"},
    "歷史": {"ability": "INT", "en": "History"},
    "調查": {"ability": "INT", "en": "Investigation"},
    "自然": {"ability": "INT", "en": "Nature"},
    "宗教": {"ability": "INT", "en": "Religion"},
    "馴獸": {"ability": "WIS", "en": "Animal Handling"},
    "洞悉": {"ability": "WIS", "en": "Insight"},
    "醫藥": {"ability": "WIS", "en": "Medicine"},
    "察覺": {"ability": "WIS", "en": "Perception"},
    "求生": {"ability": "WIS", "en": "Survival"},
    "欺瞞": {"ability": "CHA", "en": "Deception"},
    "威嚇": {"ability": "CHA", "en": "Intimidation"},
    "表演": {"ability": "CHA", "en": "Performance"},
    "說服": {"ability": "CHA", "en": "Persuasion"},
}

# 常見別名（LLM 或使用者可能寫出的說法）
SKILL_ALIASES = {
    "潛行": "隱匿", "躲藏": "隱匿", "stealth": "隱匿",
    "開鎖": "巧手", "撬鎖": "巧手", "妙手": "巧手",
    "偵察": "察覺", "觀察": "察覺", "聆聽": "察覺", "perception": "察覺",
    "搜索": "調查", "investigation": "調查",
    "遊說": "說服", "交涉": "說服", "persuasion": "說服",
    "恐嚇": "威嚇", "athletics": "運動", "攀爬": "運動",
    "雜技": "特技", "平衡": "特技",
}

STANDARD_DCS = {5: "非常簡單", 10: "簡單", 15: "中等", 20: "困難", 25: "非常困難", 30: "幾乎不可能"}

# ---------------------------------------------------------------------------
# 道具目錄：LLM 只能挑道具，效果由這裡決定
# ---------------------------------------------------------------------------
ITEM_CATALOG: Dict[str, Dict[str, Any]] = {
    "治療藥水": {
        "kind": "consumable",
        "heal": "2d4+2",
        "desc": "飲用後恢復 2d4+2 點生命值（用掉一個動作）。",
    },
    "盜賊工具": {
        "kind": "tool",
        "tool_for": ["巧手"],
        "desc": "撬鎖、拆除機關必備。具備工具熟練才可加上熟練加值；未持有則該檢定處於劣勢。",
    },
    "撬棍": {
        "kind": "gear",
        "advantage_on_ability": "STR",
        "desc": "能施力槓桿時，力量檢定具有優勢。",
    },
    "麻繩": {
        "kind": "gear",
        "advantage_on_skill": "運動",
        "desc": "50 呎麻繩；攀爬或垂降時運動檢定具有優勢。",
    },
    "火把": {
        "kind": "gear",
        "removes_darkness": True,
        "desc": "提供 20 呎明亮光照，抵銷因黑暗造成的察覺／調查劣勢。",
    },
    "聖水": {
        "kind": "consumable",
        "damage_vs_undead": "2d6",
        "desc": "對不死生物或邪魔投擲，造成 2d6 光耀傷害。",
    },
}

# 失敗後果傷害上限（1 級角色，避免 LLM 開出秒殺骰）
MAX_FAIL_DAMAGE_DICE = (2, 6)


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------
def ability_mod(score: int) -> int:
    return (int(score) - 10) // 2


def fmt_signed(n: int) -> str:
    return f"+{n}" if n >= 0 else str(n)


def normalize_skill(skill: Optional[str]) -> str:
    if not skill:
        return ""
    s = str(skill).strip()
    # 去掉「敏捷-隱匿」「敏捷（隱匿）」這類前綴
    for sep in ("-", "－", "（", "(", "・", "/", " "):
        if sep in s:
            parts = [p.strip(" )）") for p in s.split(sep) if p.strip(" )）")]
            for p in reversed(parts):
                if p in SKILLS or p.lower() in SKILL_ALIASES or p in SKILL_ALIASES:
                    s = p
                    break
    if s in SKILLS:
        return s
    return SKILL_ALIASES.get(s, SKILL_ALIASES.get(s.lower(), ""))


def normalize_ability(ability: Optional[str], skill: str = "") -> str:
    if skill and skill in SKILLS and not ability:
        return SKILLS[skill]["ability"]
    a = str(ability or "").strip().upper()
    if a in ABILITY_NAMES:
        return a
    for k, v in ABILITY_NAMES.items():
        if v in str(ability or ""):
            return k
    return SKILLS[skill]["ability"] if skill in SKILLS else "DEX"


DICE_RE = re.compile(r"^\s*(\d*)\s*[dD]\s*(\d+)\s*([+-]\s*\d+)?\s*$")


def parse_dice(expr: str) -> Optional[tuple]:
    """'2d4+2' → (2, 4, 2)；無法解析回傳 None。"""
    if not expr:
        return None
    m = DICE_RE.match(str(expr))
    if not m:
        return None
    count = int(m.group(1) or 1)
    sides = int(m.group(2))
    mod = int(m.group(3).replace(" ", "")) if m.group(3) else 0
    if count < 1 or sides < 2:
        return None
    return count, sides, mod


def roll_expr(expr: str, rng: random.Random) -> Dict[str, Any]:
    parsed = parse_dice(expr)
    if not parsed:
        return {"expr": expr, "rolls": [], "mod": 0, "total": 0}
    count, sides, mod = parsed
    rolls = [rng.randint(1, sides) for _ in range(count)]
    return {"expr": expr, "rolls": rolls, "mod": mod, "total": sum(rolls) + mod}


def clamp_fail_damage(expr: str) -> str:
    parsed = parse_dice(expr)
    if not parsed:
        return ""
    count, sides, mod = parsed
    max_c, max_s = MAX_FAIL_DAMAGE_DICE
    count, sides, mod = min(count, max_c), min(sides, max_s), max(-2, min(mod, 3))
    return f"{count}d{sides}" + (fmt_signed(mod) if mod else "")


# ---------------------------------------------------------------------------
# 工具 1：技能／屬性檢定
# ---------------------------------------------------------------------------
def roll_dnd_checks(
    checks: List[Dict[str, Any]],
    character: Dict[str, Any],
    rng: Optional[random.Random] = None,
) -> List[Dict[str, Any]]:
    """依規劃 Agent 拆出的 1~3 項檢定，進行真實 1d20 擲骰並結算。"""
    rng = rng or random.Random()
    abilities = character.get("abilities", {})
    prof_bonus = int(character.get("proficiency_bonus", 2))
    skill_profs = set(character.get("skill_proficiencies", []))
    tool_profs = set(character.get("tool_proficiencies", []))
    inventory = character.get("inventory", {})

    results = []
    for raw in (checks or [])[:3]:
        skill = normalize_skill(raw.get("skill"))
        ability = normalize_ability(raw.get("ability"), skill)
        try:
            dc = int(raw.get("dc", 12))
        except (TypeError, ValueError):
            dc = 12
        dc = max(5, min(30, dc))

        a_mod = ability_mod(abilities.get(ability, 10))
        proficient = bool(skill and skill in skill_profs)
        notes: List[str] = []
        adv_sources, dis_sources = [], []

        adv_req = str(raw.get("advantage", "none")).lower()
        if adv_req.startswith("adv") or adv_req == "優勢":
            adv_sources.append(raw.get("advantage_reason") or "情境優勢")
        elif adv_req.startswith("dis") or adv_req == "劣勢":
            dis_sources.append(raw.get("advantage_reason") or "情境劣勢")

        # --- 道具效果（只認 ITEM_CATALOG） ---
        for item in raw.get("items", []) or []:
            item = str(item).strip()
            spec = ITEM_CATALOG.get(item)
            if not spec:
                notes.append(f"「{item}」不在道具目錄中，不提供加值")
                continue
            if inventory.get(item, 0) <= 0:
                notes.append(f"背包中沒有「{item}」")
                if spec.get("tool_for") and skill in spec["tool_for"]:
                    dis_sources.append(f"未持有{item}")
                continue
            if spec.get("tool_for") and skill in spec["tool_for"]:
                if item in tool_profs:
                    proficient = True
                    notes.append(f"使用{item}（具工具熟練）")
                else:
                    notes.append(f"使用{item}（無工具熟練，不加熟練加值）")
            if spec.get("advantage_on_ability") == ability:
                adv_sources.append(f"{item}槓桿")
            if spec.get("advantage_on_skill") and spec["advantage_on_skill"] == skill:
                adv_sources.append(f"使用{item}")
            if spec.get("removes_darkness") and dis_sources:
                dis_sources = [d for d in dis_sources if "黑暗" not in d and "昏暗" not in d]
                notes.append(f"{item}照明抵銷黑暗劣勢")

        # 需要工具卻沒選工具（例如開鎖）
        if skill == "巧手" and raw.get("requires_tool") and not any(
            i in (raw.get("items") or []) for i in ("盜賊工具",)
        ):
            dis_sources.append("徒手開鎖")

        has_adv, has_dis = bool(adv_sources), bool(dis_sources)
        if has_adv and has_dis:
            mode = "none"
            notes.append("優勢與劣勢互相抵銷")
        elif has_adv:
            mode = "advantage"
        elif has_dis:
            mode = "disadvantage"
        else:
            mode = "none"

        r1 = rng.randint(1, 20)
        rolls = [r1]
        kept = r1
        if mode != "none":
            r2 = rng.randint(1, 20)
            rolls.append(r2)
            kept = max(r1, r2) if mode == "advantage" else min(r1, r2)

        p_bonus = prof_bonus if proficient else 0
        modifier = a_mod + p_bonus
        total = kept + modifier
        success = total >= dc

        dice_txt = f"1d20({kept})" if mode == "none" else (
            f"{'優勢' if mode == 'advantage' else '劣勢'} 1d20({rolls[0]},{rolls[1]}→{kept})"
        )
        parts = [dice_txt, f"{ABILITY_NAMES[ability]} {fmt_signed(a_mod)}"]
        if p_bonus:
            parts.append(f"熟練 +{p_bonus}")
        formula = " + ".join(parts) + f" = {total} vs DC {dc}"

        results.append({
            "label": str(raw.get("label") or (skill and f"{ABILITY_NAMES[ability]}（{skill}）檢定") or f"{ABILITY_NAMES[ability]}檢定"),
            "ability": ability,
            "ability_name": ABILITY_NAMES[ability],
            "skill": skill,
            "dc": dc,
            "dc_label": STANDARD_DCS.get(dc, ""),
            "mode": mode,
            "advantage_sources": adv_sources,
            "disadvantage_sources": dis_sources,
            "rolls": rolls,
            "kept": kept,
            "ability_mod": a_mod,
            "proficiency": p_bonus,
            "modifier": modifier,
            "total": total,
            "success": success,
            "natural": 20 if kept == 20 else (1 if kept == 1 else None),
            "formula": formula,
            "notes": notes,
            "on_fail_damage": clamp_fail_damage(raw.get("on_fail_damage", "")),
        })
    return results


# ---------------------------------------------------------------------------
# 工具 2：近戰攻擊
# ---------------------------------------------------------------------------
def roll_attack(
    character: Dict[str, Any],
    target: Optional[Dict[str, Any]],
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    rng = rng or random.Random()
    if not target:
        return {"status": "no_target", "message": "目前沒有可攻擊的目標。"}
    if not target.get("in_melee_range", False):
        return {
            "status": "out_of_range",
            "target": target.get("name"),
            "distance": target.get("distance"),
            "message": f"與{target.get('name')}相距 {target.get('distance')} 格，超出 5 呎近戰範圍，需先移動靠近。",
        }

    weapon = character.get("weapon", {"name": "長劍", "dice": "1d8", "magic": 0})
    str_mod = ability_mod(character.get("abilities", {}).get("STR", 10))
    prof = int(character.get("proficiency_bonus", 2))
    magic = int(weapon.get("magic", 0))
    atk_bonus = str_mod + prof + magic
    dmg_mod = str_mod + magic

    d20 = rng.randint(1, 20)
    total = d20 + atk_bonus
    ac = int(target.get("ac", 12))
    crit = d20 == 20
    hit = crit or (d20 != 1 and total >= ac)

    result = {
        "status": "resolved",
        "target_id": target.get("id"),
        "target": target.get("name"),
        "target_ac": ac,
        "d20": d20,
        "attack_bonus": atk_bonus,
        "attack_total": total,
        "hit": hit,
        "crit": crit,
        "formula": f"1d20({d20}) + 攻擊加值 {fmt_signed(atk_bonus)} = {total} vs AC {ac}",
    }
    if hit:
        parsed = parse_dice(weapon.get("dice", "1d8")) or (1, 8, 0)
        count = parsed[0] * (2 if crit else 1)
        rolls = [rng.randint(1, parsed[1]) for _ in range(count)]
        dmg = max(1, sum(rolls) + dmg_mod)
        new_hp = max(0, int(target.get("hp", 0)) - dmg)
        result.update({
            "damage_rolls": rolls,
            "damage_mod": dmg_mod,
            "damage": dmg,
            "target_hp_after": new_hp,
            "target_defeated": new_hp <= 0,
            "damage_formula": f"{count}d{parsed[1]}({'+'.join(map(str, rolls))}) {fmt_signed(dmg_mod)} = {dmg} 點揮砍傷害",
        })
    return result


# ---------------------------------------------------------------------------
# 工具 3：角色狀態管理
# ---------------------------------------------------------------------------
def update_character(
    character: Dict[str, Any],
    item_uses: Optional[List[str]] = None,
    damage_events: Optional[List[Dict[str, str]]] = None,
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    """使用消耗品、結算傷害，回傳新的角色狀態與事件清單。"""
    rng = rng or random.Random()
    char = copy.deepcopy(character)
    inv = char.setdefault("inventory", {})
    events: List[Dict[str, Any]] = []

    for item in item_uses or []:
        item = str(item).strip()
        spec = ITEM_CATALOG.get(item)
        if not spec or spec.get("kind") != "consumable":
            continue
        if inv.get(item, 0) <= 0:
            events.append({"type": "item_missing", "item": item, "text": f"背包裡已經沒有{item}了。"})
            continue
        if spec.get("heal"):
            roll = roll_expr(spec["heal"], rng)
            old = int(char.get("hp", 0))
            char["hp"] = min(int(char.get("max_hp", old)), old + roll["total"])
            inv[item] -= 1
            events.append({
                "type": "heal", "item": item, "rolls": roll["rolls"], "amount": roll["total"],
                "hp_before": old, "hp_after": char["hp"],
                "text": f"飲用{item}：{spec['heal']}({'+'.join(map(str, roll['rolls']))}) = 恢復 {roll['total']} 點（HP {old} → {char['hp']}）",
            })
        else:
            # 其他消耗品（例如聖水）只扣數量，效果由攻擊流程處理
            inv[item] -= 1
            events.append({"type": "consume", "item": item, "text": f"使用了{item}。"})

    for ev in damage_events or []:
        expr = clamp_fail_damage(ev.get("dice", ""))
        if not expr:
            continue
        roll = roll_expr(expr, rng)
        dmg = max(1, roll["total"])
        old = int(char.get("hp", 0))
        char["hp"] = max(0, old - dmg)
        events.append({
            "type": "damage", "source": ev.get("source", "失敗後果"), "dice": expr,
            "rolls": roll["rolls"], "amount": dmg, "hp_before": old, "hp_after": char["hp"],
            "text": f"{ev.get('source', '失敗後果')}：{expr}({'+'.join(map(str, roll['rolls']))}) = {dmg} 點傷害（HP {old} → {char['hp']}）",
        })

    inv_clean = {k: v for k, v in inv.items() if v > 0}
    char["inventory"] = inv_clean
    return {"character": char, "events": events}


# 給 Gemini 參考的工具說明（放進系統提示）
def describe_catalog_for_prompt(inventory: Dict[str, int]) -> str:
    lines = []
    for name, qty in inventory.items():
        spec = ITEM_CATALOG.get(name)
        if spec and qty > 0:
            lines.append(f"- {name} ×{qty}：{spec['desc']}")
    return "\n".join(lines) or "（背包是空的）"
