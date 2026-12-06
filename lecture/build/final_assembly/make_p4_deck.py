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

# --- review round 1 (R1-01, R1-02, R1-06, R1-10, R1-14) ----------------------------------
def replace_para(slide, startswith, new_text):
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            if "".join(r.text for r in p.runs).strip().startswith(startswith):
                set_para(p, new_text)
                return
    raise KeyError(startswith)

def edit_notes(slide, old, new):
    tf = slide.notes_slide.notes_text_frame
    assert old in tf.text, old
    tf.text = tf.text.replace(old, new)

S29, S30, S31, S33, S34, S35, S36, S38, S39 = (slides[i - 1] for i in (29, 30, 31, 33, 34, 35, 36, 38, 39))
replace_para(S29, "Include defensive rules", "Include defensive rules in prompts: enforce parameterized queries, "
             "disallow shell=True, use an approved password-hashing library (e.g. Argon2id).")
edit_notes(S29, "requiring bcrypt hashing", "requiring an approved password-hashing library such as Argon2id")
for s_ in (S30, S31):
    for sh in s_.shapes:
        if sh.has_table:
            for cell in sh.table.rows[0].cells:
                if cell.text.strip() == "OWASP category":
                    set_para(cell.text_frame.paragraphs[0], "OWASP Top 10 (2021)")
replace_para(S33, "Making Security Review", "Making Security Review Non-Skippable in the Agentic Workflow")
replace_para(S34, "The deploying organization", "The deploying team owns review and release decisions for code "
             "produced by AI agents. “The AI generated it” is not an excuse.")
replace_para(S34, "AI workflows must comply", "Map which rules apply (GDPR, PCI DSS, SOC 2, ISO 27001) and keep "
             "automated logs as review evidence.")
replace_para(S34, "Agents must never access", "Use synthetic fixtures; never commit real user records. Process "
             "production personal data only as the purpose requires.")
edit_notes(S34, "the organization deploying the system is entirely responsible for its outputs.",
           "the organization deploying the system remains accountable for reviewing and releasing what it ships. "
           "Which regulations apply depends on the system and the data it processes.")
replace_para(S35, "(Jun 2025 / arXiv:2503.18813)", "(NeurIPS 2024 / arXiv:2406.13352)")
replace_para(S35, "SOTA defenses achieve", "Measures task utility and attack success under prompt injection.")
replace_para(S35, "Attack success rates exceed", "Reviewed studies report >85% attack success with adaptive strategies.")
edit_notes(S35, "As you can see, AI-Generated code is still highly vulnerable to attacks developed against humans.",
           "These studies evaluate attacks on tool-using agents and AI coding assistants: indirect prompt injection "
           "still succeeds often, even against current defences.")
replace_para(S36, "4.6", "4.6 Chapter Recap")
for sh in S36.shapes:
    if sh.is_placeholder and sh.text_frame.text.startswith("Part 4 Summary"):
        set_para(sh.text_frame.paragraphs[0], "Chapter Recap & Key Takeaways")
edit_notes(S36, "To wrap up Part 4, remember that there are many vulnerabilities in AI-generated code, so agentic "
           "coding must always be paired with rigorous verification before you can safely harness the productivity "
           "of AI coding assistants. Let's move on to the next part.",
           "This card set recaps the whole chapter: injection, the confused deputy, supply chain, MCP, architectural "
           "defences and AI-generated code. For Part 4 the key point is the last card: agentic coding must be paired "
           "with rigorous verification. Let's finish with one practical check: dependency auditing.")
replace_para(S38, "Appended to shared workflow", "Mark dependency-scan as a required check so a failing audit "
             "blocks the merge.")
replace_para(S39, "Appended to shared workflow", "Enable Pipelines must succeed so a failed dependency-scan "
             "blocks the merge.")
edit_notes(S38, "jobs like dependency-scan execute pip-audit and output JSON artifacts whenever unmitigated "
           "vulnerabilities or unvetted packages are introduced.",
           "the dependency-scan job runs pip-audit, fails when a resolved package has a published advisory, and "
           "uploads the JSON report either way. Mark it as a required check so the failure blocks the merge. "
           "pip-audit does not flag a package just because nobody reviewed it.")
S38.notes_slide.notes_text_frame.text = (S38.notes_slide.notes_text_frame.text.rstrip() +
    "\n\nThe complete file: lab/part4-dependency-audit/ci/github-actions-security.yml.")
S39.notes_slide.notes_text_frame.text = (S39.notes_slide.notes_text_frame.text.rstrip() +
    "\n\nThe complete file, including merge-request rules: lab/part4-dependency-audit/ci/gitlab-ci.yml."
    "\n\nClose: the two runs establish the gate. The vulnerable pins fail the required check and the merge is "
    "blocked; the fixed pins pass and the merge is allowed. That is the evidence a reviewer needs.")

for s in slides:
    scale_tree(s._element)
prs.slide_width, prs.slide_height = 12192000, 6858000
prs.save(B / "cuong_scaled.pptx")
print("ok")
