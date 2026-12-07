"""Render Part 3 HTML slides 2-20 to 2880x1620 JPEGs (round-two frames for slides 8 and 11)."""
import asyncio, glob, os
from playwright.async_api import async_playwright
from PIL import Image
SC = r"C:/Users/Chien/AppData/Local/Temp/claude/17de54951fbeb83f/25a39018-4b32-4005-a8c6-a419cffc962f/scratchpad"
KEEP = list(range(2, 21))  # HTML slides 2..20 (drop cover 1 and thank-you 21)
# animated two-round demos: (fraction of the SVG cycle for round one, for round two)
PHASES = {8: (0.42, 0.88), 11: (0.40, 0.90)}
DUR = {8: 16.0, 11: 14.0}
def gnum(k): return 72 if k == 20 else 33 + k   # final session deck: Part 3 on slides 35-52, refs on 72
CHROME = r"""([k, num]) => {
  const s = document.querySelectorAll('.slide')[k-1];
  const fh = s.querySelector('.fh');
  if (fh) {
    let t = fh.textContent;
    const m = t.match(/^(\d+)\.\s*(.*)$/);
    if (m) t = '3.' + m[1] + ' \u00b7 ' + m[2];
    else if (t === 'References') t = 'References \u00b7 Part 3';
    fh.textContent = t;
  }
  const fn = s.querySelector('.fnum'); if (fn) fn.textContent = String(num);
  if (k === 3) {   // review R2: only three of the five incidents were shown in Parts 1-2
    s.querySelectorAll('p').forEach(p => {
      if (p.textContent === 'Five 2025 cases you have seen, one line each')
        p.textContent = 'Three returning cases and two new ones';
    });
  }
  if (k === 4) {   // review R2: two of the five are researcher demonstrations
    s.querySelectorAll('p.cap').forEach(p => {
      if (p.textContent.startsWith('Five public incidents'))
        p.textContent = 'Five 2025 examples, including two researcher demonstrations. Sources on the References slide.';
    });
  }
  if (k === 6) {   // review R1-03: the trifecta is a path, tagging only raises the bar
    s.querySelectorAll('p').forEach(p => {
      if (p.textContent.startsWith('All three together'))
        p.innerHTML = '<b>All three together = a path to a leak.</b> Take away <b class="red">any one</b> and that path closes.';
    });
    s.querySelectorAll('td.tffix').forEach(td => {
      if (td.textContent.startsWith('tag it'))
        td.innerHTML = 'split reader / writer<br><span style="font-size:.78em;color:#595959">tagging only raises the bar</span>';
    });
  }
}"""
FREEZE = r"""([k, t]) => {
  const s = document.querySelectorAll('.slide')[k-1];
  s.querySelectorAll('svg').forEach(v => { if (v.pauseAnimations) { v.pauseAnimations(); v.setCurrentTime(t); } });
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="msedge")
        pg = await b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        await pg.goto("file:///" + SC + "/m3.html")
        await pg.add_style_tag(content=".hud,#notes{display:none!important}")
        for k in KEEP:
            await pg.evaluate(CHROME, [k, gnum(k)])
            await pg.keyboard.press("Home")
            for _ in range(k - 1):
                await pg.keyboard.press("ArrowRight")
            await pg.wait_for_timeout(3500)
            if k in PHASES:
                for tag, frac in zip(("", "b"), PHASES[k]):
                    await pg.evaluate(FREEZE, [k, DUR[k] * frac])
                    await pg.wait_for_timeout(300)
                    await pg.screenshot(path=f"{SC}/build/p3png/p3-{k:02d}{tag}.png")
            else:
                await pg.screenshot(path=f"{SC}/build/p3png/p3-{k:02d}.png")
        await b.close()
asyncio.run(main())
tot = 0
for f in sorted(glob.glob(SC + "/build/p3png/*.png")):
    im = Image.open(f).convert("RGB").resize((2880, 1620), Image.LANCZOS)
    out = f.replace("p3png", "p3jpg").replace(".png", ".jpg")
    im.save(out, quality=92, optimize=True, subsampling=0)
    tot += os.path.getsize(out)
print("jpg total MB", round(tot / 1e6, 1))
