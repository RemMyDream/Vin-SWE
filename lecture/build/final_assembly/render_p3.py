import asyncio
from playwright.async_api import async_playwright
SC = r"C:/Users/Chien/AppData/Local/Temp/claude/17de54951fbeb83f/25a39018-4b32-4005-a8c6-a419cffc962f/scratchpad"
KEEP = list(range(2, 21))  # HTML slides 2..20 (drop cover 1 and thank-you 21)
def gnum(k): return 61 if k == 20 else 27 + k
JS = r"""([k, num]) => {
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
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="msedge")
        pg = await b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        await pg.goto("file:///" + SC + "/m3.html")
        await pg.add_style_tag(content=".hud,#notes{display:none!important}")
        for k in KEEP:
            await pg.evaluate(JS, [k, gnum(k)])
            await pg.keyboard.press("Home")
            for _ in range(k - 1):
                await pg.keyboard.press("ArrowRight")
            await pg.wait_for_timeout(3500)
            await pg.screenshot(path=f"{SC}/build/p3png/p3-{k:02d}.png")
        await b.close()
asyncio.run(main())
from PIL import Image
import glob, os
tot = 0
for f in sorted(glob.glob(SC + "/build/p3png/*.png")):
    im = Image.open(f).convert("RGB").resize((2880, 1620), Image.LANCZOS)
    out = f.replace("p3png", "p3jpg").replace(".png", ".jpg")
    im.save(out, quality=92, optimize=True, subsampling=0)
    tot += os.path.getsize(out)
print("jpg total MB", round(tot / 1e6, 1))
