"""Repro: zoom+pan the dependency web, then click a lens tab.
Bug: layout re-centers but the roamed viewport persists -> blank canvas.
Prints the series zoom after the lens click and saves before/after shots.
"""
import sys, time
from playwright.sync_api import sync_playwright

URL = "http://localhost:8124/"
TAG = sys.argv[1] if len(sys.argv) > 1 else "before"

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={"width": 1500, "height": 950}).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.goto(URL, wait_until="networkidle", timeout=60000)
    time.sleep(2.5)
    pg.locator("#graph").scroll_into_view_if_needed()
    time.sleep(1.5)

    box = pg.locator("#graph").bounding_box()
    cx, cy = box["x"] + box["width"]/2, box["y"] + box["height"]/2

    # zoom in hard (wheel), then pan far away from an empty corner
    pg.mouse.move(cx, cy)
    for _ in range(6):
        pg.mouse.wheel(0, -240); time.sleep(0.15)
    sx, sy = box["x"] + 40, box["y"] + 40   # corner: likely empty space
    pg.mouse.move(sx, sy); pg.mouse.down()
    pg.mouse.move(sx + 900, sy + 500, steps=12); pg.mouse.up()
    time.sleep(0.5)
    pg.mouse.move(sx, sy); pg.mouse.down()
    pg.mouse.move(sx + 900, sy + 400, steps=12); pg.mouse.up()
    time.sleep(0.6)

    pg.click('[data-lens="taiwan"]')
    time.sleep(1.8)

    state = pg.evaluate("""() => {
      const ch = echarts.getInstanceByDom(document.getElementById('graph'));
      const s = ch.getOption().series[0];
      return {zoom: s.zoom ?? null, center: s.center ?? null};
    }""")
    pg.locator("#graph").screenshot(path=f"verify/blank-{TAG}.png")
    b.close()

print(TAG, "| post-lens-click series state:", state, "| pageerrors:", errs or "none")
