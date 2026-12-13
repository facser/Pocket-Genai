"""把 src/pages 裡的頁面套上共用版型，輸出成 GitHub Pages 可直接提供的靜態 HTML。

用法（在倉庫根目錄）：  python src/build.py
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

SITE = {
    "name": "Pocket DM 法典",
    "course": "政大「文字與圖像生成原理」",
    "term": "2026 秋季學期",
    "repo": "https://github.com/facser/genai-portfolio",
    "updated": dt.date.today().isoformat(),
}

# 章節順序就是作品集的敘事順序（第 11 週沒有作業；第 6、7 週是同一份作業）
CHAPTERS = [
    dict(slug="w01", no="第 01 週", short="優勢值多少？", title="優勢值多少？用一條函數曲線回答跑團老問題",
         color="--gold", one="手繪風函數圖：一般、優勢、劣勢三條命中率曲線，以及「優勢在 DC 11 約等於 +5」的數學證明。",
         tags=["NumPy", "pandas", "Matplotlib xkcd", "蒙地卡羅模擬"]),
    dict(slug="w02", no="第 02 週", short="角色卡讀卡機", title="角色卡讀卡機：讓神經網路讀懂手寫的屬性值",
         color="--azure", one="自己設計 MLP 辨識手寫數字，再延伸成讀取紙本角色卡、換算屬性調整值。",
         tags=["Keras MLP", "MNIST", "架構比較", "瀏覽器推論"]),
    dict(slug="w03", no="第 03 週", short="找不到 DM 的玩家", title="找不到 DM 的玩家：AI 地下城主的需求定義",
         color="--teal", one="把「湊不到團、沒有 DM」的痛點，拆成輸入、輸出、資料與能力四個面向，成為整學期的起點。",
         tags=["需求分析", "使用情境", "系統輸入輸出"]),
    dict(slug="w04", no="第 04 週", short="三小時的冒險", title="三小時的冒險：用 Prompt 迭代寫出可上桌的團本",
         color="--crimson", one="從一句話 prompt 到結構化規格，比較兩個模型寫出的 One-shot 團本，記錄每一次修正。",
         tags=["Prompt Engineering", "Gemini", "GPT", "模型比較"]),
    dict(slug="w05", no="第 05 週", short="Pocket DM v0.1", title="Pocket DM v0.1：Vibe Coding 出 3D 戰棋桌",
         color="--moss", one="單一 HTML 檔、Three.js 等距視角、探索／戰鬥雙模式狀態機——第一個能玩的版本。",
         tags=["Vibe Coding", "Three.js", "狀態機", "GitHub Pages"]),
    dict(slug="w06-07", no="第 06–07 週", short="會查規則書的 DM", title="會查規則書的 DM：D&D 5e 規則 RAG",
         color="--azure", one="把 SRD 規則書切塊、嵌入、建索引，讓 DM 回答前先翻書，並用一份題庫量化檢索命中率。",
         tags=["RAG", "EmbeddingGemma", "FAISS", "檢索評估"]),
    dict(slug="w08", no="第 08 週", short="真的擲骰", title="真的擲骰：規劃＋工具呼叫的跑團 Agent",
         color="--crimson", one="規劃 Agent 拆解檢定、Python 真實擲骰、敘事 Agent 只負責說故事，數字一個都不能改。",
         tags=["Tool Use", "Planning", "Gemini", "兩階段 Agent"]),
    dict(slug="w09", no="第 09 週", short="給 AI 的協作規範", title="給 AI 的協作規範：AGENTS.md 與規則圖鑑網站",
         color="--teal", one="先寫規範、再讓 AI 動手：配色、用語、檔案結構全部明文化，AI 產出的網站才會一致。",
         tags=["AGENTS.md", "Tailwind", "規範驅動開發"]),
    dict(slug="w10", no="第 10 週", short="一顆 d20 開始的冒險", title="一顆 d20 開始的冒險：LLM Wiki 與教學簡報",
         color="--gold", one="raw → wiki → 簡報三層知識庫，搭配 lint、簡報檢查與渲染檢查三道自動關卡。",
         tags=["LLM Wiki", "知識工程", "自動檢查", "HTML 簡報"]),
    dict(slug="w12", no="第 12 週", short="d20 法典", title="《d20 法典》：統一風格圖像 Agent",
         color="--crimson", one="角色 × 規則的展覽海報系列：固定版面骨架、風格規範、迭代與修補全記錄，並延伸成 Live2D 與 3D。",
         tags=["圖像生成", "風格一致性", "Live2D", "圖生 3D"]),
    dict(slug="final", no="期末專案", short="Pocket DM", title="Pocket DM：一位會查規則、真的擲骰、看得見戰場的 AI 地下城主",
         color="--gold", one="前面十章的能力全部組在一起：RAG、多 Agent、真實擲骰、Three.js 3D 場景，改編《失落的凡戴爾礦坑》第一章。",
         tags=["RAG", "Multi-Agent", "FastAPI", "Three.js"]),
]
for c in CHAPTERS:
    c["href"] = "index.html" if c["slug"] == "home" else (
        "final/index.html" if c["slug"] == "final" else f"weeks/{c['slug']}/index.html")

DOCS = [
    dict(md="weeks/w04/modules/v1-gemini-initial.md", out="weeks/w04/modules/v1-gemini-initial.html",
         title="《聖灰之淚》第一版（一句話 prompt）", no="第 04 週・團本", back="weeks/w04/index.html",
         desc="只給一句話時，Gemini 寫出的團本：比較像大綱。", color="--crimson"),
    dict(md="weeks/w04/modules/final-gemini.md", out="weeks/w04/modules/final-gemini.html",
         title="《柏德之門的遺產》Gemini 3.5 Flash-Lite 版", no="第 04 週・團本", back="weeks/w04/index.html",
         desc="結構化 prompt 下 Gemini 寫出的完整團本。", color="--crimson"),
    dict(md="weeks/w04/modules/final-gpt.md", out="weeks/w04/modules/final-gpt.html",
         title="《柏德之門的遺產》GPT-5.6 Luna 版", no="第 04 週・團本", back="weeks/w04/index.html",
         desc="同一份 prompt 下 GPT 寫出的完整團本。", color="--crimson"),
]

D20 = (ROOT / "assets" / "d20.svg").read_text(encoding="utf-8").replace(
    '<svg ', '<svg aria-hidden="true" ', 1)
GH = ('<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0a8 8 0 0 0-2.53 15.59c.4.07.55-.17.55-.38v-1.33'
      'c-2.23.48-2.7-1.07-2.7-1.07-.36-.92-.89-1.17-.89-1.17-.73-.5.05-.49.05-.49.8.06 1.23.83 1.23.83.71 1.22 1.87.87 '
      '2.33.66.07-.52.28-.87.5-1.07-1.78-.2-3.65-.89-3.65-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 '
      '2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.07-1.87 3.75-3.66 '
      '3.95.29.25.54.73.54 1.48v2.2c0 .21.15.46.55.38A8 8 0 0 0 8 0Z"/></svg>')


SLOTS: list[dict] = []   # 本次建置用到的所有圖像欄位（產生 ASSETS-TODO.md）

# 暫代圖：欄位的正式圖還沒放進來時，先借用倉庫裡現有的圖（object-position 決定裁切位置）。
# 正式圖一放進對應路徑，重新建置就會自動換掉。
FALLBACK: dict[str, tuple[str, str]] = {
    "assets/img/hero-keyart.webp": ("weeks/w12/img/work-00-pocket-dm.webp", "50% 50%"),
    "cast/img/keyart.webp": ("cast/img/lineup.webp", "50% 30%"),
    "weeks/w12/img/cover.webp": ("weeks/w12/img/work-c04-venomfang.webp", "50% 35%"),
    "final/img/cover.webp": ("final/img/act1-tavern.webp", "50% 40%"),
    "weeks/w12/img/work-cover.webp": ("weeks/w12/img/char-pocket-dm.webp", "50% 20%"),
    "weeks/w12/img/live2d-ingame.webp": ("cast/img/agatha.webp", "50% 25%"),
}


def exists(path: str) -> bool:
    """模板用：只有檔案存在時才放的圖（例如要實際執行才會有的截圖）。"""
    return (ROOT / path).exists()
_current_root = ""


def slot(path: str, ratio: str = "16/9", label: str = "", hint: str = "", alt: str = "",
         cls: str = "", zoom: bool = True) -> str:
    """圖像預留欄位：檔案存在就顯示圖片，不存在就顯示虛線框並註明要放的檔名與比例。

    path 是相對於倉庫根目錄的路徑，例如 weeks/w01/img/cover.webp。
    """
    exists = (ROOT / path).exists()
    fb = FALLBACK.get(path) if not exists else None
    if fb and not (ROOT / fb[0]).exists():
        fb = None
    SLOTS.append(dict(path=path, ratio=ratio, label=label, hint=hint, exists=exists, fallback=fb[0] if fb else ""))
    src = _current_root + (fb[0] if fb else path)
    style = f"aspect-ratio:{ratio}" + (f";object-position:{fb[1]}" if fb else "")
    if exists or fb:
        img = f'<img src="{src}" alt="{alt or label}" loading="lazy" style="{style};width:100%;object-fit:cover">'
        return (f'<a class="zoom slot-img {cls}" href="{src}" data-cap="{label}">{img}</a>' if zoom
                else f'<span class="slot-img {cls}">{img}</span>')
    return (f'<span class="slot {cls}" style="{style}" role="img" aria-label="預留圖像：{label}">'
            f'<b>{label}</b><code>{path}</code><small>比例 {ratio.replace("/", ":")}'
            f'{"・" + hint if hint else ""}</small></span>')


# 直接從資料夾開網頁（file://）時不能 fetch 本機檔案：建置時替這些資料檔各寫一份 .js，
# 由 assets/d20data.js（遊戲頁內建同樣的小函式）用 <script> 載入。資料檔更新後重新建置即可同步。
DATA_JS = [
    "weeks/w02/model/mlp_int8.json",
    "weeks/w02/model/mlp_int8.bin",
    "weeks/w08/traces.json",
    "final/play/data/rules_fallback.json",
    "final/play/models/aiden.glb",
    "final/play/models/sword.glb",
    "final/play/models/shield.glb",
    "final/play/models/goblin.glb",
    "final/play/models/scimitar.glb",
]


def write_data_js() -> None:
    import base64, json as _json
    for rel in DATA_JS:
        f = ROOT / rel
        if f.suffix == ".json":
            body = _json.dumps(_json.loads(f.read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
        else:
            body = '"' + base64.b64encode(f.read_bytes()).decode("ascii") + '"'
        f.with_name(f.name + ".js").write_text(
            "(window.D20_DATA=window.D20_DATA||{})[document.currentScript.src]=" + body + ";\n", encoding="utf-8")


def write_todo() -> None:
    rows = ["# 圖像預留欄位清單", "",
            "把圖片存成下表的檔名放進對應路徑，再執行 `python src/build.py`，網頁就會自動換成圖片。",
            "✅ 已有正式圖；🔁 暫借倉庫裡的其他圖；⬜ 空著（頁面上不顯示或顯示虛線框）。", "",
            "| 狀態 | 檔案路徑 | 比例 | 用途 | 說明 |", "|---|---|---|---|---|"]
    seen = set()
    for s in SLOTS:
        if s["path"] in seen:
            continue
        seen.add(s["path"])
        mark = '✅' if s['exists'] else ('🔁' if s['fallback'] else '⬜')
        hint = s['hint'] + (f"（目前暫借 `{s['fallback']}`）" if s['fallback'] else "")
        rows.append(f"| {mark} | `{s['path']}` | {s['ratio'].replace('/', ':')} | {s['label']} | {hint} |")
    (ROOT / "ASSETS-TODO.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> None:
    global _current_root
    env = Environment(loader=FileSystemLoader(str(SRC)), undefined=StrictUndefined,
                      autoescape=False, trim_blocks=True, lstrip_blocks=True)
    env.globals["slot"] = slot
    env.globals["exists"] = exists
    pages = [dict(slug="home", src="pages/home.html", out="index.html",
                  title="從一顆 d20 到 AI 地下城主", color="--gold",
                  desc="政大「文字與圖像生成原理」一學期作品集：十一個章節，一位 AI 地下城主。",
                  prev=None, next=None)]
    for i, c in enumerate(CHAPTERS):
        src = SRC / "pages" / f"{c['slug']}.html"
        if not src.exists():
            continue
        pages.append(dict(c, src=f"pages/{c['slug']}.html", out=c["href"], desc=c["one"],
                          prev=CHAPTERS[i - 1] if i > 0 else None,
                          next=CHAPTERS[i + 1] if i + 1 < len(CHAPTERS) else None))
    # 角色設定頁（不屬於任何一週，放在期末之後）
    pages.append(dict(slug="cast", src="pages/cast.html", out="cast/index.html", no="角色設定",
                      title="冒險人物誌：失落的凡戴爾礦坑", color="--crimson",
                      desc="Pocket DM 改編自《失落的凡戴爾礦坑》：主角、說書人、第一章登場角色與怪物圖鑑的設定。",
                      prev=None, next=None))
    # Markdown 文件頁（團本、規格書等長文），套用 templates/doc.html 的閱讀版型
    import mistune
    md = mistune.create_markdown(plugins=["table", "strikethrough"], escape=False)
    for d in DOCS:
        text = (ROOT / d["md"]).read_text(encoding="utf-8")
        pages.append(dict(slug=d["out"], src="templates/doc.html", out=d["out"], title=d["title"],
                          desc=d["desc"], color=d.get("color", "--gold"), prev=None, next=None,
                          no=d["no"], back=d["back"], body=md(text), source=d["md"]))
    for p in pages:
        depth = p["out"].count("/")
        _current_root = "../" * depth
        html = env.get_template(p["src"]).render(
            page=p, site=SITE, chapters=CHAPTERS, root="../" * depth, d20=D20, gh=GH)
        out = ROOT / p["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print("built", p["out"])
    write_todo()
    write_data_js()
    missing = sum(1 for s in {s["path"]: s for s in SLOTS}.values() if not s["exists"])
    print(f"圖像欄位：{len({s['path'] for s in SLOTS})} 個，尚缺 {missing} 個（見 ASSETS-TODO.md）")


if __name__ == "__main__":
    main()
