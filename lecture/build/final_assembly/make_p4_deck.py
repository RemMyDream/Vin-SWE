"""Scale Cuong's Part 4 slides from 10x5.625in to 13.333x7.5in (x4/3) and fix two factual issues."""
import copy, re
from pathlib import Path
from pptx import Presentation
B = Path(__file__).parent
K = 4 / 3
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

def sc(el, *attrs):
    for a in attrs:
        if a in el.attrib:
            el.set(a, str(int(round(int(el.get(a)) * K))))

def scale_tree(root):
    for el in root.iter():
        if not isinstance(el.tag, str):
            continue
        tag = el.tag.split("}")[-1]
        if tag in ("off", "chOff"):
            sc(el, "x", "y")
        elif tag in ("ext", "chExt") and "cx" in el.attrib:
            sc(el, "cx", "cy")
        elif tag in ("rPr", "defRPr", "endParaRPr"):
            sc(el, "sz", "spc")
        elif tag in ("spcPts", "buSzPts"):
            sc(el, "val")
        elif tag == "ln":
            sc(el, "w")
        elif tag == "bodyPr":
            sc(el, "lIns", "tIns", "rIns", "bIns")
        elif tag == "pPr" or re.fullmatch(r"lvl\dpPr", tag):
            sc(el, "marL", "indent")
        elif tag == "gridCol":
            sc(el, "w")
        elif tag == "tr":
            sc(el, "h")
        elif tag == "tcPr":
            sc(el, "marL", "marR", "marT", "marB")
        elif tag in ("outerShdw", "innerShdw"):
            sc(el, "dist", "blurRad")
        elif tag == "tab":
            sc(el, "pos")

def set_para(p, text):
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)

prs = Presentation(B / "deck_cuong.pptx")
slides = list(prs.slides)

# --- slide 37: pip-audit results checked on 2026-12-06 (pip-audit 2.10.1) --------------
s37 = slides[36]
for sh in s37.shapes:
    if not sh.has_text_frame:
        continue
    t = sh.text_frame.text
    if t.startswith("$ pip-audit") and "Found 2" in t:
        ps = sh.text_frame.paragraphs
        set_para(ps[-1], "Found 39 known vulnerabilities in 4 packages (flask, requests, idna, urllib3) - exit 1")
    elif t.startswith("# Update requests"):
        ps = sh.text_frame.paragraphs
        set_para(ps[0], "# Pin flask==3.1.3 and requests==2.33.0 ")
        set_para(ps[-1], "No known vulnerabilities found - exit 0")
n37 = s37.notes_slide.notes_text_frame
n37.text = n37.text + ("\n\nFact check (6 Dec 2026, pip-audit 2.10.1): the vulnerable file reports 39 known "
                       "vulnerabilities in 4 packages, because transitive idna and urllib3 are audited too. Upgrading "
                       "only requests to 2.31.0 still leaves 10 (flask 2.0.1 and later requests advisories); "
                       "flask 3.1.3 + requests 2.33.0 is clean. Counts change as advisories are published.")

# --- slide 38: upload the report even when pip-audit fails the job ----------------------
s38 = slides[37]
for sh in s38.shapes:
    if sh.has_text_frame and "upload-artifact" in sh.text_frame.text:
        for p in sh.text_frame.paragraphs:
            if "upload-artifact" in "".join(r.text for r in p.runs):
                new = copy.deepcopy(p._p)
                p._p.addnext(new)
                from pptx.text.text import _Paragraph
                np_ = _Paragraph(new, p._parent)
                indent = re.match(r"\s*", np_.runs[0].text).group(0)
                set_para(np_, indent + "  if: always()")
                break

for s in slides:
    scale_tree(s._element)
prs.slide_width, prs.slide_height = 12192000, 6858000
prs.save(B / "cuong_scaled.pptx")
print("ok")
