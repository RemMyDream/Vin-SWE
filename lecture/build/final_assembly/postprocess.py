"""Final touches on the assembled 61-slide deck."""
import re, sys
from pathlib import Path
B = Path(__file__).parent
sys.path.insert(0, r"C:/Users/Chien/AppData/Local/Temp/claude/17de54951fbeb83f/25a39018-4b32-4005-a8c6-a419cffc962f/scratchpad/kit/lecture/build")
from pptx import Presentation
from pptx_kit import C, CW, X0, card, text

def B_(t, **o):
    return (t, {"b": True, **o})

def set_text(shape, value):
    p0 = shape.text_frame.paragraphs[0]
    for p in shape.text_frame.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p0.runs[0].text = value
    for r in p0.runs[1:]:
        r._r.getparent().remove(r._r)

def by_text(slide, startswith):
    return [sh for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.startswith(startswith)]

prs = Presentation(B / "assembled.pptx")
S = list(prs.slides)
assert len(S) == 61

# 1 · cover roster: Part 4 presenter from origin/cuong's cover
cover = S[0]
slot = next(sh for sh in cover.shapes if sh.has_text_frame and sh.text_frame.text == "[Name] — [Student ID]"
            and abs(sh.top - 4.83 * 914400) < 20000 and sh.left > 6 * 914400)
set_text(slot, "Tran Chi Cuong — V202603360")
cover.notes_slide.notes_text_frame.text = (
    "Say:\nToday we examine how agentic coding tools can be redirected through text, configuration and tools, "
    "how to defend them, and how to verify what they produce. Parts 1–2 follow concrete attack flows and the "
    "authority each attack uses; Part 3 builds the defences; Part 4 covers verification and governance.")

# 2 · overview: four parts
ov = S[1]
names = {sh.name for sh in ov.shapes}
keep = {"Title 1", "Eyebrow", "Lead", "Slide number"}
for sh in list(ov.shapes):
    if sh.name not in keep:
        sh._element.getparent().remove(sh._element)
set_text(next(sh for sh in ov.shapes if sh.name == "Lead"),
         "Follow the attacker's input, limit what it can borrow, verify what ships.")
cols = [
    (C["navy"], "Part 1 · Foundations",
     [("1.1", "Why it matters"), ("1.2", "Threat modelling"),
      ("1.3", "Prompt injection")]),
    (C["red"], "Part 2 · Attack mechanisms",
     [("2.1", "Confused deputy"), ("2.2", "Authority spoofing"),
      ("2.3", "Covert exfiltration"), ("2.4", "Configuration supply chain"),
      ("2.5", "MCP poisoning & updates"), ("2.6", "Autonomous amplification")]),
    (C["navy"], "Part 3 · Defences",
     [("3.1", "Recap: real incidents"), ("3.2", "Trifecta & three layers"),
      ("3.3", "Defensive architecture"), ("3.4", "Secure prompting"),
      ("3.5", "Which control stops what"), ("3.6", "Takeaways and live demo")]),
    (C["red"], "Part 4 · Verification & governance",
     [("4.1", "AI-generated code security"), ("4.2", "Automated verification"),
      ("4.3", "Review in Verify"), ("4.4", "Accountability, compliance"),
      ("4.5", "Recent research"), ("4.6", "Takeaways"), ("4.7", "Dependency audit lab")]),
]
gap = 0.20
w = (CW - 3 * gap) / 4
for i, (col, heading, rows) in enumerate(cols):
    x = X0 + i * (w + gap)
    card(ov, x, 2.38, w, 3.79)
    text(ov, x + 0.16, 2.50, w - 0.30, 0.62, [B_(heading)], size=14, color=col)
    for j, (num, label) in enumerate(rows):
        y = 3.18 + j * 0.43
        text(ov, x + 0.16, y, 0.48, 0.30, [B_(num)], size=10.5, color=col)
        text(ov, x + 0.64, y, w - 0.76, 0.40, label, size=10.5)
text(ov, X0, 6.36, CW, 0.30,
     "Running example: an agent reads a poisoned GitHub issue. Parts 1–2 attack it; Parts 3–4 contain it and verify the output.",
     size=11.5, color=C["muted"])
ov.notes_slide.notes_text_frame.text = (
    "Say:\nPart 1 covers why security changes when an agent can use tools, how to model the threat, and how direct "
    "and indirect prompt injection work. Part 2 follows the confused deputy, authority spoofing, covert exfiltration, "
    "configuration poisoning, MCP attacks and autonomous amplification. Part 3 builds the defences: least privilege, "
    "human approval, trust boundaries, audit logs, output validation and secure prompting, then a live demo. Part 4 "
    "verifies what agents ship: insecure patterns in AI-generated code, SAST, dependency auditing, accountability and "
    "CI gates. One running example connects them: an agent summarises public GitHub issues while holding private "
    "reads and public writes.")

# 28 · Part 3 divider (copy of the Part 2 divider)
dv = S[27]
set_text(by_text(dv, "02")[0], "03")
set_text(by_text(dv, "PART 2")[0], "PART 3 · DEFENSIVE ARCHITECTURE & SECURE PROMPTING")
set_text(by_text(dv, "When the agent")[0], "Change the office, not the agent")
set_text(by_text(dv, "Confused deputy")[0],
         "Least privilege · human approval · trust boundaries · audit logs · output validation · secure prompting")
script = (B / "m3_script.md").read_text(encoding="utf-8")
intro = re.search(r"^## 1 · Title \(([\d:]+)\)\n(.*?)(?=^## )", script, re.S | re.M)
intro_text = intro.group(2).strip().replace("Hi everyone, I'm [name]. ", "Hi everyone. ")
dv.notes_slide.notes_text_frame.text = (
    "Part 3 · Defensive architecture & secure prompting (presenter: Member 3). Running story: An, the AI coding "
    "agent, gets fooled; this part changes the office so a fooled An cannot cause harm.\n\nSay:\n"
    f"[{intro.group(1)}] {intro_text}\n\n"
    "Timing checkpoints (about 14 minutes for Part 3): slide 34 at 3:40 · slide 38 at 6:25 · slide 42 at 9:55 · "
    "slide 46 at 13:10 · end 14:05. Running late? Say slide 31 in one sentence, shorten slides 39–43 to their first "
    "paragraph, keep slides 33 and 45 in full.")

# 59–61 · references
for sh_slide in (S[58], S[59]):
    set_text(by_text(sh_slide, "SOURCES")[0], "SOURCES · PARTS 1–2")

# Part 4 content slides: use the same "Title Only" layout (master with the navy header) as Parts 1-2
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
target_layout = S[16].slide_layout          # slide 17 = a Part 2 content slide
for s in S[47:58]:                          # slides 48..58
    for rel in s.part.rels.values():
        if rel.reltype == RT.SLIDE_LAYOUT:
            rel._target = target_layout.part
    assert s.slide_layout is target_layout or s.slide_layout.part is target_layout.part

# slide numbers: native number boxes on every non-picture slide
fixed = 0
for i, s in enumerate(S, 1):
    for sh in s.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if (sh.name == "Slide number" or (t.isdigit() and sh.top > 6.3 * 914400 and sh.left > 10.5 * 914400
                                          and sh.width < 0.6 * 914400)):
            if t != str(i):
                set_text(sh, str(i))
                fixed += 1
prs.save(B / "final.pptx")
print("renumbered", fixed)
