#!/usr/bin/env python3
"""Silicon Atlas verification: console errors, structural asserts, screenshots.
Usage: python3 -m http.server 8124 (in project root), then python3 verify/check.py
Or just run it — it starts its own server."""
import subprocess, sys, time, socket
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "verify"
PORT = 8124

def port_open(p):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", p)) == 0

server = None
if not port_open(PORT):
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)],
                              cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

from playwright.sync_api import sync_playwright

errors, fails = [], []

def check(name, cond, detail=""):
    if cond:
        print(f"  ✓ {name}")
    else:
        fails.append(name)
        print(f"  ✗ {name}  {detail}")

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1500, "height": 980}, device_scale_factor=2)
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(f"http://localhost:{PORT}/index.html")
    pg.wait_for_timeout(4500)

    print("— structure —")
    check("61 company chips", pg.eval_on_selector_all(".chip", "e=>e.length") == 61,
          str(pg.eval_on_selector_all(".chip", "e=>e.length")))
    check("10 stack layers", pg.eval_on_selector_all(".lrow", "e=>e.length") == 10)
    check("6 KPIs", pg.eval_on_selector_all(".kpi", "e=>e.length") == 6)
    check("8 choke cards", pg.eval_on_selector_all(".choke", "e=>e.length") == 8)
    check("7 stress signals", pg.eval_on_selector_all(".sig", "e=>e.length") == 7)
    check("tape has items", pg.eval_on_selector_all(".tk", "e=>e.length") > 80)
    check("5 ECharts canvases", pg.eval_on_selector_all("canvas", "e=>e.length") >= 5,
          str(pg.eval_on_selector_all("canvas", "e=>e.length")))

    print("— interactions —")
    pg.click('.chip[data-id="nvda"]')
    pg.wait_for_timeout(600)
    check("drawer opens", pg.is_visible("#drawer.open"))
    check("drawer shows NVIDIA", "NVIDIA" in pg.inner_text("#drawer"))
    check("drawer has bull/bear", pg.eval_on_selector_all("#drawer .case", "e=>e.length") == 2)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)
    check("drawer closes", not pg.is_visible("#drawer.open"))

    pg.click('[data-lens="taiwan"]')
    pg.wait_for_timeout(600)
    check("lens note updates", "Taiwan" in pg.inner_text("#lensnote"))
    pg.click('[data-lens="anthropic"]')
    pg.wait_for_timeout(500)
    check("anthropic lens", "Anthropic" in pg.inner_text("#lensnote"))
    pg.click('[data-lens="silicon"]')
    pg.wait_for_timeout(500)
    check("silicon lens", "merchant" in pg.inner_text("#lensnote"))
    pg.click('[data-lens="memory"]')
    pg.wait_for_timeout(500)
    check("memory lens", "memory complex" in pg.inner_text("#lensnote"))
    pg.click('[data-lens="all"]')
    pg.wait_for_timeout(500)

    # node focus: click NVDA once (trace), recompute position, click again (drawer)
    pg.evaluate("document.getElementById('web').scrollIntoView()")
    pg.wait_for_timeout(2000)
    node_px = """() => {
      const s = gr.getModel().getSeriesByIndex(0).getData();
      const i = s.indexOfName('NVDA');
      const l = s.getItemLayout(i);
      const p = gr.convertToPixel({seriesIndex: 0}, l);
      const r = document.getElementById('graph').getBoundingClientRect();
      return [r.left + p[0], r.top + p[1]];
    }"""
    pos = pg.evaluate(node_px)
    pg.mouse.click(pos[0], pos[1])
    pg.wait_for_timeout(900)
    check("web focus traces NVDA", "NVIDIA" in pg.inner_text("#lensnote")
          and "supplier" in pg.inner_text("#lensnote"))
    pg.wait_for_timeout(1400)
    pos = pg.evaluate(node_px)
    pg.mouse.click(pos[0], pos[1])
    pg.wait_for_timeout(700)
    check("second click opens card", pg.is_visible("#drawer.open") and "NVIDIA" in pg.inner_text("#drawer"))
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)
    corner = pg.evaluate("() => { const r = document.getElementById('graph').getBoundingClientRect(); return [r.left + 18, r.top + 18]; }")
    pg.mouse.click(corner[0], corner[1])  # empty canvas space clears focus
    pg.wait_for_timeout(500)
    check("empty click resets", "All connections" in pg.inner_text("#lensnote"))

    pg.click('[data-view="scatter"]')
    pg.wait_for_timeout(800)
    check("market toggle", "growth" in pg.inner_text("#markettitle").lower())
    pg.click('[data-view="tree"]')
    pg.wait_for_timeout(600)

    rows = pg.eval_on_selector_all("#scr tbody tr", "e=>e.length")
    check("screener rows", rows >= 50, str(rows))
    first = pg.inner_text("#scr tbody tr:first-child td:first-child")
    pg.click("#scr th:nth-child(5)")  # sort by 12-mo
    pg.wait_for_timeout(300)
    after = pg.inner_text("#scr tbody tr:first-child td:first-child")
    check("screener sorts", first != after, f"{first}->{after}")
    pg.click("#scr tbody tr:first-child")
    pg.wait_for_timeout(500)
    check("screener row opens drawer", pg.is_visible("#drawer.open"))
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(300)

    print("— screenshots —")
    pg.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(OUT / "01-hero.png"))
    for sid, name in [("flow", "02-flow"), ("stack-s", "03-stack"), ("web", "04-web"),
                      ("market", "05-market"), ("capex", "06-capex"), ("risk", "07-risk")]:
        pg.evaluate(f"document.getElementById('{sid}').scrollIntoView()")
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / f"{name}.png"))
    pg.evaluate("window.scrollTo(0,0)")
    pg.click('.chip[data-id="tsm"]')
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(OUT / "08-drawer.png"))
    pg.keyboard.press("Escape")
    pg.screenshot(path=str(OUT / "09-full.png"), full_page=True)

    m = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
    m.on("pageerror", lambda e: errors.append("MOBILE: " + str(e)))
    m.goto(f"http://localhost:{PORT}/index.html")
    m.wait_for_timeout(4000)
    m.screenshot(path=str(OUT / "10-mobile-hero.png"))
    m.evaluate("document.getElementById('flow').scrollIntoView()")
    m.wait_for_timeout(800)
    m.screenshot(path=str(OUT / "11-mobile-flow.png"))
    b.close()

print("— console —")
real = [e for e in errors if "favicon" not in e]
for e in real[:10]:
    print("  ERR:", e[:200])
print(f"\n{'PASS' if not fails and not real else 'FAIL'}: {len(fails)} assert fails, {len(real)} console errors")
if server:
    server.terminate()
sys.exit(1 if (fails or real) else 0)
