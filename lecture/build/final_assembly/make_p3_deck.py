"""Part 3 (HTML deck) -> full-bleed picture slides with speaker notes from the M3 script."""
import re, sys, copy
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu
B = Path(__file__).parent
script = (B / "m3_script.md").read_text(encoding="utf-8")

# "## 5 · Recap: the Supabase MCP leak (1:00)" -> {5: "(1:00) body"}
sections = {}
for m in re.finditer(r"^## (\d+(?:–\d+)?) · (.+?) \(([\d:]+)\)\n(.*?)(?=^## |^---|\Z)", script, re.S | re.M):
    key, title, t, body = m.groups()
    body = re.sub(r"\n{3,}", "\n\n", body.strip())
    sections[key] = f"[{t}] {body}"
def tail(name):
    m = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", script, re.S | re.M)
    return m.group(1).strip() if m else ""
questions = tail("Likely questions")

prs = Presentation(B / "deck_wt.pptx")
blank = next(l for l in prs.slide_layouts if l.name == "Blank")
# delete every existing slide
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst):
    prs.part.drop_rel(sldId.rId)
    sldIdLst.remove(sldId)

PRE = "Part 3 · Defensive architecture & secure prompting (presenter: Member 3).\n\nSay:\n"
for k in range(2, 21):
    s = prs.slides.add_slide(blank)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    s.shapes.add_picture(str(B / "p3jpg" / f"p3-{k:02d}.jpg"), 0, 0, prs.slide_width, prs.slide_height)
    key = "20–21" if k == 20 else str(k)
    note = PRE + sections[key]
    if k == 19:
        note += "\n\nLikely questions:\n" + questions
    s.notes_slide.notes_text_frame.text = note
prs.save(B / "p3.pptx")
print("p3 slides:", len(prs.slides), "sections parsed:", sorted(sections, key=lambda x: int(x.split('–')[0])))
