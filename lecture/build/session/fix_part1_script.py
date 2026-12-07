"""Renumber the Part 1 script for the session deck (session map inserted as slide 4) and update lab paths."""
import re
from pathlib import Path

p = Path(r"C:/Users/Chien/orca/Vin-SWE/lecture/part1_script.md")
s = p.read_text(encoding="utf-8")

# headings "## Slide N ·" for N >= 4 move down by one
s = re.sub(r"^## Slide (\d+) ·", lambda m: f"## Slide {int(m.group(1)) + (1 if int(m.group(1)) >= 4 else 0)} ·",
           s, flags=re.M)

EDITS = [
    ("**Deck:** `lecture/COMP5320_Agentic_Security.pptx` (slides 1-16)",
     "**Deck:** `lecture/COMP5320_Agentic_Security.pptx` (slides 1-17, then Lab 1 on slides 18-19)"),
    ("**Companion materials:** `lab/part1-prompt-injection/` (Wayground 10-question workbook, safe offline notebook, "
     "Issue #247 local fixtures)",
     "**Companion materials:** `lab/Chapter9_Lab.ipynb` Section 1 (the Issue #247 exercise, run as Lab 1 right after "
     "this part), `lab/mentor/COMP5320_Chapter9_Wayground_Quiz.xlsx` (10-question workbook) and `lab/mentor/live_demo/` "
     "(Issue #247 local fixtures)"),
    ("(2.5 min, slides 1-3)", "(3 min, slides 1-4)"),
    ("then run the 25-second show-of-hands poll on slide 3.",
     "run the 25-second show-of-hands poll on slide 3, and show the session map on slide 4 (lecture and lab in one flow)."),
    ("(2 min, slides 4-6)", "(2 min, slides 5-7)"),
    ("(3 min, slides 7-9)", "(3 min, slides 8-10)"),
    ("(4.5 min, slides 10-14)", "(4.5 min, slides 11-15)"),
    ("(2.5 min, slides 15-16)", "(2.5 min, slides 16-17)"),
    ("point students to the 10-question Wayground quiz and Part 1 offline lab, and hand straight to Chien for Part 2 "
     "(Confused Deputy).",
     "point students to the 10-question Wayground quiz, run Lab 1 (slides 18-19, notebook Section 1, 15 min), then hand "
     "to Chien for Part 2 (Confused Deputy)."),
    ("Part 3 (Slide 34)", "Part 3 (Slide 39)"),
    ("For hands-on practice and review, the full 10-question Wayground quiz and our safe offline Issue #247 notebook "
     "sit in `lab/part1-prompt-injection/`.",
     "Now you try it yourself: open `lab/Chapter9_Lab.ipynb`, run Setup, and work through Section 1, the same Issue #247 "
     "with the log in front of you (Lab 1, slides 18-19). The 10-question Wayground quiz is in `lab/mentor/` for review."),
    ("Hand-off to Chien (Part 2): Notice whose permissions the attacker just borrowed",
     "Hand-off to Chien (Part 2), after Lab 1: Notice whose permissions the attacker just borrowed"),
    ("nhắc Wayground 10 câu và lab Part 1 rồi chuyển thẳng sang Chiến (Part 2).",
     "nhắc Wayground 10 câu, chạy Lab 1 (notebook Section 1, slide 18-19) rồi mới chuyển sang Chiến (Part 2)."),
    ("Source file: `lab/part1-prompt-injection/COMP5320_Chapter9_Wayground_Quiz.xlsx`",
     "Source file: `lab/mentor/COMP5320_Chapter9_Wayground_Quiz.xlsx`"),
]
for old, new in EDITS:
    if old not in s:
        raise SystemExit(f"not found: {old[:80]!r}")
    s = s.replace(old, new, 1)

MAP = """## Slide 4 · Session map: one session, one story (40 s)

Today is one story told twice: once in the lecture, once with your hands. An is Acme's AI coding agent. After each part of the lecture you open the same notebook, `lab/Chapter9_Lab.ipynb`, and do exactly that part: Issue #247 after Part 1, the seven attacks after Part 2, An's office rules and Break An after Part 3, and the release checks after Part 4. The last cell asks one question: can An ship? Please open the notebook now and run the Setup cell, so Lab 1 starts on time.

**Cue (VN):** Chỉ vào 4 cột (bài giảng → lab) và dòng Sign-off; nhắc cả lớp mở notebook, chạy ô Setup ngay bây giờ.

"""
anchor = "## Slide 5 · Part 1 divider: Foundations"
if anchor not in s:
    raise SystemExit("divider heading not found")
s = s.replace(anchor, MAP + anchor, 1)
p.write_text(s, encoding="utf-8", newline="\n")
print("part1_script.md updated")
