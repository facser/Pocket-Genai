"""N10 簡報檢查節點：python tools/check_slides.py [--report run-log/xxx.md]
檢查項目：
  C1 結構：投影片數量、必要角色（cover/quiz/recap/sources）、每張都有 data-wiki
  C2 追溯：data-wiki 指到的頁面必須存在
  C3 數字追溯：每張投影片「看得到的數字」都必須出現在它引用的 wiki 頁（含 data-why 等之後會顯示的文字）
  C4 用語：台灣用語黑名單、簡體字
  C5 認知負擔：每張可見文字太長就警告
  C6 自足性：不可載入外部 script/css（GitHub Pages 離線也能播）
ERROR → exit 1，依訊息退回 N9（排版）、N7（大綱）或 N5（wiki 缺資料）。"""
import re, sys, pathlib
from html.parser import HTMLParser
from common import ROOT, WIKI, check_terms, numeric_tokens

HTML = ROOT / "slides" / "index.html"
REQUIRED_ROLES = {"cover", "quiz", "recap", "sources"}
NO_NUMBER_CHECK = {"sources"}          # 來源頁有網址與授權文字，不做數字追溯
MAX_CHARS = 360


class SlideParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slides, self.cur, self.depth, self.skip = [], None, 0, 0
        self.external = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "link") and (a.get("src", "") + a.get("href", "")).startswith("http"):
            self.external.append(a.get("src") or a.get("href"))
        if tag in ("script", "style"):
            self.skip += 1
        if tag == "section" and "slide" in (a.get("class") or ""):
            self.cur = {"attrs": a, "text": [], "line": self.getpos()[0]}
            self.depth = 1
            return
        if self.cur is not None:
            self.cur["text"].append(" ")      # 元素之間補空白，避免 <td>8</td><td>10</td> 黏成 810
            if tag == "section":
                self.depth += 1
            for k in ("data-why", "title", "aria-label"):
                if k in a:
                    self.cur["text"].append(" " + a[k] + " ")

    def handle_endtag(self, tag):
        if self.cur is not None:
            self.cur["text"].append(" ")
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        if self.cur is not None and tag == "section":
            self.depth -= 1
            if self.depth == 0:
                self.cur["text"] = re.sub(r"\s+", " ", "".join(self.cur["text"])).strip()
                self.slides.append(self.cur)
                self.cur = None

    def handle_data(self, data):
        if self.cur is not None and not self.skip:
            self.cur["text"].append(data)


def main():
    p = SlideParser()
    p.feed(HTML.read_text(encoding="utf-8"))
    report = []
    pages = {q.stem: q.read_text(encoding="utf-8") for q in WIKI.glob("*.md")}

    n = len(p.slides)
    if not 12 <= n <= 20:
        report.append(("ERROR", f"C1 投影片數量 {n}，應在 12～20 張"))
    roles = {s["attrs"].get("data-role") for s in p.slides}
    for r in REQUIRED_ROLES - roles:
        report.append(("ERROR", f"C1 缺少必要投影片 data-role=\"{r}\""))
    for url in p.external:
        report.append(("ERROR", f"C6 載入外部資源 {url}，簡報應能離線播放"))

    for k, s in enumerate(p.slides, 1):
        tag = f"第 {k} 張（HTML 第 {s['line']} 行，{s['attrs'].get('data-role', '?')}）"
        wiki = [w.strip() for w in (s["attrs"].get("data-wiki") or "").split(",") if w.strip()]
        if not wiki:
            report.append(("ERROR", f"C1 {tag} 沒有 data-wiki"))
            continue
        missing_pages = [w for w in wiki if w not in pages]
        if missing_pages:
            report.append(("ERROR", f"C2 {tag} 引用不存在的 wiki 頁 {missing_pages}"))
        text = s["text"]
        report += [(sev, f"C4 {tag} {msg.split('：', 1)[1]}") for sev, msg in check_terms(text, tag)]
        visible = len(re.sub(r"\s", "", text))
        if visible > MAX_CHARS and s["attrs"].get("data-role") not in NO_NUMBER_CHECK:
            report.append(("WARN", f"C5 {tag} 可見文字 {visible} 字，超過 {MAX_CHARS}，新手可能讀不完"))
        if s["attrs"].get("data-role") in NO_NUMBER_CHECK:
            continue
        pool = set()
        for w in wiki:
            pool |= numeric_tokens(pages.get(w, ""))
        facts = re.sub(r"\bQ\d+", " ", text)   # 「Q4｜」是對應討論紀錄的問題編號，不是規則數字
        bad = sorted(t for t in numeric_tokens(facts) if t not in pool)
        if bad:
            report.append(("ERROR", f"C3 {tag} 數字 {bad} 在引用的 wiki 頁 {wiki} 找不到"))

    errors = [r for r in report if r[0] == "ERROR"]
    warns = [r for r in report if r[0] == "WARN"]
    out = [f"## check_slides：{n} 張投影片，ERROR {len(errors)}、WARN {len(warns)}", ""]
    out += [f"- **{sev}** {msg}" for sev, msg in report] or ["- 全部通過 ✅"]
    text = "\n".join(out)
    print(text)
    if "--report" in sys.argv:
        path = pathlib.Path(sys.argv[sys.argv.index("--report") + 1])
        with path.open("a", encoding="utf-8") as f:
            f.write(text + "\n\n")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
