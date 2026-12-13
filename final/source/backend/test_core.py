"""核心邏輯單元測試（不需要 Gemini / FAISS）：python -m pytest test_core.py 或 python test_core.py"""
import random

from agents import DungeonMaster, audit_narrative, mock_plan
from rag import RuleRetriever
from tools import roll_attack, roll_dnd_checks, update_character

CH = {
    "name": "艾登", "level": 1, "hp": 9, "max_hp": 12, "ac": 16,
    "abilities": {"STR": 16, "DEX": 14, "CON": 14, "INT": 10, "WIS": 12, "CHA": 10},
    "proficiency_bonus": 2, "skill_proficiencies": ["運動", "察覺"], "tool_proficiencies": [],
    "inventory": {"治療藥水": 1, "盜賊工具": 1, "撬棍": 1},
    "weapon": {"name": "長劍", "dice": "1d8", "magic": 0},
}
GATE = {"mode": "EXPLORATION", "enemies": [], "options": [
    {"action": "PUSH_OPEN_GATE", "label": "推開木柵門", "keywords": ["撬開木柵門", "推開木柵門"]},
    {"action": "LISTEN_AT_GATE", "label": "[感知・察覺] 聆聽 (DC 11)", "check": {"ability": "WIS", "skill": "察覺", "dc": 11}, "keywords": ["聽"]},
]}


def test_modifiers_and_proficiency():
    r = roll_dnd_checks([{"ability": "STR", "skill": "運動", "dc": 12}], CH, random.Random(1))[0]
    assert r["modifier"] == 3 + 2 and r["total"] == r["kept"] + 5


def test_crowbar_gives_advantage_and_unknown_item_gives_nothing():
    r = roll_dnd_checks([{"ability": "STR", "skill": "運動", "dc": 12, "items": ["撬棍", "+5魔法戒指"]}], CH, random.Random(2))[0]
    assert r["mode"] == "advantage" and len(r["rolls"]) == 2 and r["kept"] == max(r["rolls"])
    assert r["modifier"] == 5  # 不在道具目錄的東西不給加值


def test_potion_heal_capped_and_consumed():
    out = update_character(CH, ["治療藥水"], [], random.Random(3))
    assert out["character"]["hp"] <= 12 and "治療藥水" not in out["character"]["inventory"]


def test_fail_damage_is_clamped():
    out = update_character(CH, [], [{"source": "測試", "dice": "10d12+9"}], random.Random(4))
    assert out["events"][0]["dice"] == "2d6+3"


def test_attack_out_of_range():
    r = roll_attack(CH, {"id": "g", "name": "哥布林", "ac": 12, "hp": 7, "distance": 3, "in_melee_range": False})
    assert r["status"] == "out_of_range"


def test_planner_validation_forces_script_dc():
    dm = DungeonMaster(RuleRetriever(None).load())
    plan = dm.validate_plan({"checks": [{"label": "聽", "ability": "WIS", "skill": "察覺", "dc": 25}],
                             "story_action": "LISTEN_AT_GATE", "use_items": ["火球"]}, {"scene": GATE, "character": CH})
    assert plan["checks"][0]["dc"] == 11 and plan["use_items"] == []


def test_story_requires_success():
    dm = DungeonMaster(RuleRetriever(None).load())
    for seed in range(20):
        r = dm.run_turn({"declaration": "我用撬棍撬開木柵門", "selected_items": ["撬棍"], "character": CH, "scene": GATE, "seed": seed})
        assert r["story"]["execute"] == all(c["success"] for c in r["checks"])
        assert r["audit"]["ok"]


def test_compound_action_split():
    p = mock_plan({"declaration": "我用盜賊工具撬開木柵門的鎖，並喝下治療藥水", "character": CH, "scene": {"mode": "EXPLORATION", "options": []}})
    assert [c["skill"] for c in p["checks"]] == ["巧手"] and p["use_items"] == ["治療藥水"]


def test_audit_catches_invented_numbers():
    assert not audit_narrative("你造成了 99 點傷害", '{"damage": 7}')["ok"]
    assert audit_narrative("你造成了 7 點傷害", '{"damage": 7}')["ok"]


COMBAT = {"mode": "COMBAT", "options": [], "selected_target_id": "g1",
          "enemies": [{"id": "g1", "name": "哥布林", "ac": 13, "hp": 7, "distance": 1, "in_melee_range": True}],
          "combat_resources": {"action": 1, "bonus": 1, "reaction": 1, "movement": 6, "second_wind_available": True}}


def test_combat_actions_mapped():
    for text, code in [("我舉盾撤離，退出牠的攻擊範圍", "disengage"), ("我專心閃避", "dodge"),
                       ("我用回氣喘口氣", "second_wind"), ("我全速衝刺過去", "dash")]:
        p = mock_plan({"declaration": text, "character": CH, "scene": COMBAT})
        assert p["intent_type"] == "combat_action" and p["combat_action"] == code, (text, p)
    p = mock_plan({"declaration": "我舉盾逼近，揮劍砍向眼前的哥布林", "character": CH, "scene": COMBAT})
    assert p["intent_type"] == "attack"  # 舉盾不是閃避


def test_combat_action_needs_resources():
    dm = DungeonMaster(RuleRetriever(None).load())
    spent = dict(COMBAT, combat_resources={"action": 0, "bonus": 1, "second_wind_available": False})
    p = dm.validate_plan({"intent_type": "combat_action", "combat_action": "second_wind"}, {"scene": spent, "character": CH})
    assert p["combat_action"] == "" and p["corrections"]
    p = dm.validate_plan({"intent_type": "attack", "attack_target_id": "g1"}, {"scene": spent, "character": CH})
    assert p["intent_type"] != "attack"
    p = dm.validate_plan({"intent_type": "combat_action", "combat_action": "dodge"}, {"scene": GATE, "character": CH})
    assert p["combat_action"] == ""  # 非戰鬥


def test_hidden_condition_by_meaning_and_no_dc_in_template():
    tavern = {"mode": "EXPLORATION", "talking_to": "哈莉亞・桑頓", "options": [
        {"action": "PERSUADE_REWARD", "label": "💬 向哈莉亞爭取更好的報酬", "keywords": ["報酬", "加價", "多付"],
         "check": {"ability": "CHA", "skill": "說服", "dc": 12}}]}
    dm = DungeonMaster(RuleRetriever(None).load())
    r = dm.run_turn({"declaration": "（對哈莉亞・桑頓說）這趟路很危險，你得多付一點", "character": CH, "scene": tavern, "seed": 3})
    assert r["story"]["code"] == "PERSUADE_REWARD" and r["checks"][0]["dc"] == 12
    assert "DC" not in r["narrative"]


def test_no_fail_damage_on_social_or_script_checks():
    dm = DungeonMaster(RuleRetriever(None).load())
    p = dm.validate_plan({"checks": [{"label": "講價", "ability": "CHA", "skill": "說服", "dc": 12, "on_fail_damage": "1d6"},
                                     {"label": "攀爬", "ability": "STR", "skill": "運動", "dc": 12, "on_fail_damage": "1d4"}]},
                         {"scene": {"mode": "EXPLORATION", "options": []}, "character": CH})
    assert p["checks"][0]["on_fail_damage"] == "" and p["checks"][1]["on_fail_damage"] == "1d4"
    p = dm.validate_plan({"checks": [{"label": "聽", "ability": "WIS", "skill": "察覺", "dc": 11, "on_fail_damage": "1d4"}],
                          "story_action": "LISTEN_AT_GATE"}, {"scene": GATE, "character": CH})
    assert p["checks"][0]["on_fail_damage"] == ""


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("✓", name)
