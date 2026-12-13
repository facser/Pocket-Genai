"""N6 Wiki 檢查節點：python tools/lint_wiki.py [--report run-log/xxx.md]
ERROR 會讓程式以 exit code 1 結束（流程必須退回 N5 修 wiki）。"""
import re, sys, pathlib
from common import WIKI, RAW, check_terms, numeric_tokens, normalize_source

LINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
CITE_RE = re.compile(r"\[(S\d+)\]")
SKIP = {"index.md", "log.md"}


def load_raw():
    raw = {}
    for p in sorted(RAW.glob("s*.md")):
        txt = p.read_text(encoding="utf-8")
        m = re.search(r"^id:\s*(S\d+)", txt, re.M)
        if m:
            raw[m.group(1)] = numeric_tokens(normalize_source(txt))
    return raw


def split_frontmatter(txt):
    if txt.startswith("---"):
        end = txt.index("---", 3)
        return txt[3:end], txt[end + 3:]
    return None, txt


def main():
    report = []
    raw = load_raw()
    pages = {p.stem: p for p in WIKI.glob("*.md")}
    index_links = set(LINK_RE.findall((WIKI / "index.md").read_text(encoding="utf-8")))

    for name, p in sorted(pages.items()):
        txt = p.read_text(encoding="utf-8")
        report += check_terms(txt, p.name)
        for link in LINK_RE.findall(txt):
            if link not in pages:
                report.append(("ERROR", f"{p.name}：連結 [[{link}]] 不存在"))
        if p.name in SKIP:
            continue
        if name not in index_links:
            report.append(("ERROR", f"{p.name}：孤兒頁，index.md 沒有連到它"))
        fm, body = split_frontmatter(txt)
        if fm is None or not all(k in fm for k in ("title:", "sources:", "updated:")):
            report.append(("ERROR", f"{p.name}：frontmatter 缺 title/sources/updated"))
        if "一句話解釋" not in body:
            report.append(("WARN", f"{p.name}：缺少給新手的「一句話解釋」"))

        lines = body.splitlines()
        for i, line in enumerate(lines):
            s = line.strip()
            if not s or s.startswith("#") or re.fullmatch(r"[|\-\s:]+", s):
                continue
            for sid in CITE_RE.findall(s):
                if sid not in raw:
                    report.append(("ERROR", f"{p.name}:{i+1} 引用 [{sid}] 不存在於 raw/"))
            content = CITE_RE.sub("", LINK_RE.sub("", s))
            content = re.sub(r"^\d+\.\s", "", content)          # 有序清單編號
            content = re.sub(r"`?S\d+`?", "", content)
            toks = numeric_tokens(content)
            if not toks:
                continue
            # 引用上下文：本行 → 表格前後行 → 所屬小節標題
            cites = set(CITE_RE.findall(s))
            if not cites and s.startswith("|"):
                j = i
                while j >= 0 and lines[j].strip().startswith("|"):
                    j -= 1
                k = i
                while k < len(lines) and lines[k].strip().startswith("|"):
                    k += 1
                ctx = (lines[j] if j >= 0 else "") + (lines[k] if k < len(lines) else "")
                cites = set(CITE_RE.findall(ctx)) | set(CITE_RE.findall(s))
            if not cites:
                for h in range(i, -1, -1):
                    if lines[h].lstrip().startswith("#"):
                        cites = set(CITE_RE.findall(lines[h]))
                        break
            if "[推論]" in s:
                continue
            if not cites:
                report.append(("ERROR", f"{p.name}:{i+1} 含數字但沒有來源標記：{s[:50]}"))
                continue
            pool = set().union(*(raw.get(c, set()) for c in cites))
            missing = sorted(t for t in toks if t not in pool)
            if missing:
                report.append(("ERROR", f"{p.name}:{i+1} 數字 {missing} 在引用來源 {sorted(cites)} 的 raw 筆記中找不到：{s[:50]}"))

    errors = [r for r in report if r[0] == "ERROR"]
    warns = [r for r in report if r[0] == "WARN"]
    out = [f"## lint_wiki：{len(pages)} 頁，ERROR {len(errors)}、WARN {len(warns)}", ""]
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
