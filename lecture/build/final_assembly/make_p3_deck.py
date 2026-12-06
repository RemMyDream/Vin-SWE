"""Part 3 (HTML deck) -> full-bleed picture slides with speaker notes from the M3 script."""
import re
from pathlib import Path
from pptx import Presentation
B = Path(__file__).parent
script = (B / "m3_script.md").read_text(encoding="utf-8")

sections, titles = {}, {}
for m in re.finditer(r"^## (\d+(?:–\d+)?) · (.+?) \(([\d:]+)\)\n(.*?)(?=^## |^---|\Z)", script, re.S | re.M):
    key, title, t, body = m.groups()
    sections[key] = f"[{t}] " + re.sub(r"\n{3,}", "\n\n", body.strip())
    titles[key] = title
def tail(name):
    m = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", script, re.S | re.M)
    return m.group(1).strip() if m else ""

# review round 1: wording fixes in the notes (R1-03, R1-04, R1-10)
EDITS = {
    "4": [("You've seen all five of these already, so I'll go fast.",
           "You've already met three of these: GitHub MCP and Supabase, both researcher demonstrations, and the "
           "Replit deletion. Amazon Q and Nx are new, so one line each.")],
    "8": [("[play the animation]", "[round one is on screen]"), ("[round two]", "[click: round two appears]")],
    "11": [("[play the animation]", "[round one is on screen]"), ("[round two]", "[click: round two appears]")],
    "16": [("If a reply tries to sneak in a command, it doesn't fit the form, so it gets rejected. I mean, you can't "
            "write a malicious essay if you only get four fields.",
            "This validator rejects an unstructured reply, like the one with a curl command on the left. The meme is "
            "the optimistic version: text inside a valid field still needs independent checks before any action is "
            "authorised.")],
}
for key, pairs in EDITS.items():
    for old, new in pairs:
        assert old in sections[key], (key, old)
        sections[key] = sections[key].replace(old, new)

prs = Presentation(B / "deck_wt.pptx")
blank = next(l for l in prs.slide_layouts if l.name == "Blank")
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst):
    prs.part.drop_rel(sldId.rId)
    sldIdLst.remove(sldId)

PRE = "Part 3 · Defensive architecture & secure prompting (presenter: Member 3).\n\nSay:\n"
REFS = (B / "p3_refs.txt").read_text(encoding="utf-8")
for k in range(2, 21):
    key = "20–21" if k == 20 else str(k)
    s = prs.slides.add_slide(blank)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    title = "References" if k == 20 else titles[key]
    pic = s.shapes.add_picture(str(B / "p3jpg" / f"p3-{k:02d}.jpg"), 0, 0, prs.slide_width, prs.slide_height)
    pic.name = "Part 3 slide"
    pic._element.nvPicPr.cNvPr.set("descr", f"Part 3 slide: {title}")
    if (B / "p3jpg" / f"p3-{k:02d}b.jpg").exists():
        over = s.shapes.add_picture(str(B / "p3jpg" / f"p3-{k:02d}b.jpg"), 0, 0, prs.slide_width, prs.slide_height)
        over.name = "Round two"
        over._element.nvPicPr.cNvPr.set("descr", f"Part 3 slide: {title}, round two (the defence applied)")
    if k == 20:
        note = "Say:\nReference material for Part 3 (defences). The slides will be on Canvas.\n\nSources:\n" + REFS
    else:
        note = PRE + sections[key]
    if k == 19:
        note += "\n\nLikely questions:\n" + tail("Likely questions")
    s.notes_slide.notes_text_frame.text = note
prs.save(B / "p3.pptx")
print("p3 slides:", len(prs.slides))
