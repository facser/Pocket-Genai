"""共用工具：用語檢查、簡體字檢查、數字擷取。"""
import json, re, pathlib, sys

sys.stdout.reconfigure(encoding="utf-8")  # Windows 主控台預設 cp950，避免 ✅ 等字元印不出來

ROOT = pathlib.Path(__file__).resolve().parent.parent
WIKI = ROOT / "llm-wiki" / "wiki"
RAW = ROOT / "llm-wiki" / "raw"
TERMS = json.loads((ROOT / "tools" / "terms_tw.json").read_text(encoding="utf-8"))

# 注意：simplified_chars 裡的「骰」「属」等需排除繁簡同形字
SIMPLIFIED = set(TERMS["simplified_chars"]) - set("骰")

CN_NUM = {"一": "1", "二": "2", "兩": "2", "三": "3", "四": "4", "五": "5",
          "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}

DICE_RE = re.compile(r"\d+d\d+")      # 有顆數的骰子才算「數值」
BARE_DIE_RE = re.compile(r"(?<![\dA-Za-z])d\d+")  # 單純的 d20 是記法，不算數值
NUM_RE = re.compile(r"\d+(?:\.\d+)?")


def check_terms(text, where):
    """回傳 [(severity, message)]；含 lint-ignore-terms 標記的行不檢查（例如列出禁用詞的說明行）"""
    out = []
    text = "\n".join(l for l in text.splitlines() if "lint-ignore-terms" not in l)
    for t in TERMS["terms"]:
        for m in re.finditer(re.escape(t["bad"]), text):
            ctx = text[max(0, m.start() - 4): m.end() + 4]
            if "except" in t and re.search(t["except"], ctx):
                continue
            out.append((t["severity"].upper(),
                        f"{where}：用語「{t['bad']}」→ 建議「{t['good']}」（…{ctx.strip()}…）"))
    simp = sorted({c for c in text if c in SIMPLIFIED})
    if simp:
        out.append(("ERROR", f"{where}：疑似簡體字 {''.join(simp)}"))
    return out


def numeric_tokens(text):
    """擷取數字 token：骰子記法整串保留（1d20、2d6），其餘取整數或小數。"""
    tokens = set(DICE_RE.findall(text))
    stripped = BARE_DIE_RE.sub(" ", DICE_RE.sub(" ", text))
    tokens |= set(NUM_RE.findall(stripped))
    return tokens


def normalize_source(text):
    """把來源中的中文數字也轉成阿拉伯數字，避免「三次」對不到「3 次」。"""
    extra = "".join(CN_NUM.get(c, "") + " " for c in text if c in CN_NUM)
    return text + " " + extra


def token_in(token, haystack_tokens):
    return token in haystack_tokens
