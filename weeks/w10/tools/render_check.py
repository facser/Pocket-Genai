"""N11 視覺檢查：用無頭瀏覽器逐張截圖，並偵測內容是否超出畫面或壓到頁尾。
python tools/render_check.py [--report run-log/xxx.md]"""
import sys, pathlib, asyncio, shutil
sys.stdout.reconfigure(encoding="utf-8")
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "run-log" / "screenshots"
SIZES = [(1280, 720), (1920, 1080)]

JS = """() => {
  const s = document.querySelector('.slide.active');
  const footerTop = document.querySelector('.footer').getBoundingClientRect().top;
  let maxBottom = 0;
  s.querySelectorAll('*').forEach(el => { const r = el.getBoundingClientRect(); if (r.height) maxBottom = Math.max(maxBottom, r.bottom); });
  return {overflow: s.scrollHeight - s.clientHeight, maxBottom, footerTop, h: innerHeight};
}"""

async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, problems = [], []
    async with async_playwright() as p:
        chrome = shutil.which("google-chrome")  # 有系統 Chrome 就用；否則用 playwright 內建的 chromium
        b = await p.chromium.launch(executable_path=chrome) if chrome else await p.chromium.launch()
        for w, h in SIZES:
            page = await b.new_page(viewport={"width": w, "height": h})
            await page.goto((ROOT / "slides" / "index.html").as_uri())
            n = await page.evaluate("document.querySelectorAll('.slide').length")
            for k in range(1, n + 1):
                await page.evaluate(f"location.hash='#{k}'; location.reload()")
                await page.wait_for_timeout(450)
                m = await page.evaluate(JS)
                bad = m["overflow"] > 2 or m["maxBottom"] > m["footerTop"] + 2
                if bad:
                    problems.append(f"{w}×{h} 第 {k} 張：內容底部 {m['maxBottom']:.0f}px 超過頁尾 {m['footerTop']:.0f}px（溢出 {m['overflow']}px）")
                if w == 1280:
                    await page.screenshot(path=str(OUT / f"slide-{k:02d}.png"))
            rows.append(f"{w}×{h}：{n} 張")
        await b.close()
    text = "\n".join([f"## render_check：{'、'.join(rows)}，問題 {len(problems)} 個", ""] +
                     ([f"- **ERROR** {x}" for x in problems] or ["- 全部通過 ✅"]))
    print(text)
    if "--report" in sys.argv:
        with open(sys.argv[sys.argv.index("--report") + 1], "a", encoding="utf-8") as f:
            f.write(text + "\n\n")
    sys.exit(1 if problems else 0)

asyncio.run(main())
