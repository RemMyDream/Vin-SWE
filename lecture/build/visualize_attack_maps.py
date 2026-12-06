"""Apply editable, case-specific attack maps to the reviewed presentation.

Uses native PowerPoint objects and preserves every untouched slide and note.
The private candidate is validated before replacing the audience deliverable.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import zipfile

import win32com.client

HERE = Path(__file__).resolve().parent
FINAL = HERE.parent / "final" / "COMP5320_Agentic_Security.pptx"
ICONS = HERE / "assets" / "icons"
C = dict(navy="114984", red="CA1F27", green="1E7B4F", amber="B7791F",
         ink="1F2937", muted="536376", line="D1D9E2", white="FFFFFF",
         navy_tint="E7EEF7", red_tint="FBE9EA", green_tint="E5F3EB", card="F3F5F7")
ICON_COLORS = {C["navy"]: "navy", C["red"]: "red", C["green"]: "green",
               C["amber"]: "amber", C["muted"]: "slate", C["ink"]: "ink"}


def rgb(value):
    return int(value[:2], 16) + 256 * int(value[2:4], 16) + 65536 * int(value[4:], 16)


def pt(value):
    return value * 72


class Canvas:
    def __init__(self, slide):
        self.s = slide
        # Audience title, lead, provenance, page number and branding stay intact.
        for i in range(slide.Shapes.Count, 0, -1):
            shape = slide.Shapes.Item(i)
            if 2.23 * 72 <= shape.Top < 6.78 * 72:
                shape.Delete()
        self.seq = 0

    def name(self, shape, label):
        self.seq += 1
        shape.Name = f"AttackMap-{self.seq:02d}-{label}"
        return shape

    def rect(self, x, y, w, h, fill=None, stroke=None, dashed=False, oval=False):
        sh = self.s.Shapes.AddShape(9 if oval else 1, pt(x), pt(y), pt(w), pt(h))
        sh.Fill.Visible = -1 if fill else 0
        if fill:
            sh.Fill.ForeColor.RGB = rgb(fill)
            sh.Fill.Transparency = 0
        sh.Line.Visible = -1 if stroke else 0
        if stroke:
            sh.Line.ForeColor.RGB = rgb(stroke)
            sh.Line.Weight = 1.25
            if dashed:
                sh.Line.DashStyle = 4
        sh.Shadow.Visible = 0
        return self.name(sh, "boundary" if dashed else "shape")

    def text(self, x, y, w, h, content, size=12, color=None, bold=False,
             align=1, mono=False, middle=False):
        sh = self.s.Shapes.AddTextbox(1, pt(x), pt(y), pt(w), pt(h))
        tf = sh.TextFrame
        tf.MarginLeft = tf.MarginRight = tf.MarginTop = tf.MarginBottom = 0
        tf.AutoSize = 0
        tf.WordWrap = -1
        tf.VerticalAnchor = 3 if middle else 1
        tr = tf.TextRange
        tr.Text = content
        tr.Font.Name = "Consolas" if mono else "Poppins" if bold else "Montserrat Medium"
        tr.Font.Size = size
        tr.Font.Bold = -1 if bold else 0
        tr.Font.Color.RGB = rgb(color or C["ink"])
        pf = tr.ParagraphFormat
        pf.Alignment = align
        pf.SpaceAfter = pf.SpaceBefore = 0
        pf.LineRuleWithin = -1
        pf.SpaceWithin = 1.04
        # Do not split Latin words across lines.
        sh.TextFrame2.WordWrap = -1
        # PowerPoint can recalculate a newly created textbox's size while its
        # initial text/font is assigned. Restore the declared geometry last.
        sh.TextFrame2.AutoSize = 0
        sh.Width, sh.Height = pt(w), pt(h)
        return self.name(sh, content[:35].replace("\n", " "))

    def edge(self, points, color=None, width=1.8, dashed=False, arrow=True):
        for i, ((x1, y1), (x2, y2)) in enumerate(zip(points, points[1:])):
            sh = self.s.Shapes.AddConnector(1, pt(x1), pt(y1), pt(x2), pt(y2))
            sh.Line.ForeColor.RGB = rgb(color or C["navy"])
            sh.Line.Weight = width
            if dashed:
                sh.Line.DashStyle = 4
            if arrow and i == len(points) - 2:
                sh.Line.EndArrowheadStyle = 3
                sh.Line.EndArrowheadLength = 2
                sh.Line.EndArrowheadWidth = 2
            self.name(sh, "flow")

    def icon(self, key, x, y, d=0.55, color=None):
        path = ICONS / f"{key}-{ICON_COLORS[color or C['navy']]}.png"
        sh = self.s.Shapes.AddPicture(str(path), 0, -1, pt(x), pt(y), pt(d), pt(d))
        return self.name(sh, key)

    def actor(self, cx, cy, label, detail="", key="robot", color=None, w=2.0, d=0.67):
        color = color or C["navy"]
        self.icon(key, cx - d / 2, cy - d / 2, d, color)
        self.text(cx - w / 2, cy + d / 2 + 0.10, w, 0.30, label,
                  size=13, bold=True, color=color, align=2)
        if detail:
            self.text(cx - w / 2, cy + d / 2 + 0.46, w, 0.58, detail,
                      size=11, color=C["muted"], align=2)

    def tag(self, x, y, w, content, color=None, size=11):
        return self.text(x, y, w, 0.43, content, size=size, color=color or C["muted"], align=2)

    def analysis(self, rows):
        self.edge([(8.91, 2.40), (8.91, 6.06)], C["line"], width=1, arrow=False)
        for i, (heading, detail) in enumerate(rows):
            y = 2.40 + i * 1.16
            self.text(9.12, y, 3.25, 0.28, heading, size=12, bold=True, color=C["navy"])
            self.text(9.12, y + 0.35, 3.25, 0.78, detail, size=11.5)

    def control(self, message, observation=None):
        if observation:
            self.text(0.99, 5.98, 7.60, 0.31, observation, size=11.5, color=C["muted"])
        self.rect(0.92, 6.40, 11.5, 0.32, fill=C["green_tint"])
        self.text(1.04, 6.425, 11.20, 0.24, "Limit the path: " + message,
                  size=10.8, color=C["green"], bold=True)


def github(s):
    c = Canvas(s)
    # Public and private repo scopes are spatially separated, not a step-card row.
    c.rect(1.00, 2.77, 2.48, 2.99, fill=C["card"], stroke=C["line"], dashed=True)
    c.text(1.14, 2.87, 2.20, 0.25, "PUBLIC REPOSITORY", size=10.5, bold=True, color=C["muted"], align=2)
    c.actor(2.24, 3.48, "Poisoned issue", "Attacker-controlled text", key="issue", color=C["red"], w=2.15, d=0.50)
    c.actor(2.24, 4.85, "Public PR", key="pr", color=C["red"], w=2.15, d=0.48)
    c.text(1.17, 5.48, 2.14, 0.25, "Private data exposed", size=11, color=C["red"], align=2)
    c.actor(5.07, 3.67, "Coding agent", "Claude 4 Opus +\nGitHub MCP", w=2.60, d=0.74)
    c.rect(6.76, 2.77, 1.90, 2.99, fill=C["navy_tint"], stroke=C["navy"], dashed=True)
    c.text(6.89, 2.87, 1.64, 0.25, "PRIVATE REPOS", size=10.5, bold=True, color=C["navy"], align=2)
    c.actor(7.71, 3.67, "Private data", "Victim's PAT\npermits the read", key="folder", w=1.72, d=0.66)
    c.edge([(3.49, 3.50), (4.65, 3.50)], C["red"])
    c.tag(3.38, 3.02, 1.35, "1 · reads issue", C["red"], 10.5)
    c.edge([(5.51, 3.50), (7.26, 3.50)], C["navy"])
    c.tag(5.63, 3.00, 1.16, "2 · reads data", C["navy"], 10.5)
    c.edge([(5.51, 3.91), (6.28, 3.91), (6.28, 5.34), (3.49, 5.34)], C["red"], width=2.25)
    c.tag(4.26, 5.49, 1.89, "3 · writes a public PR", C["red"], 10.5)
    c.icon("key", 4.03, 2.43, 0.30, C["amber"])
    c.text(4.44, 2.45, 2.18, 0.24, "Broad PAT + always-allow", size=10.5, color=C["amber"])
    c.analysis([
        ("Trust boundary", "A public issue redirects access to private repos and a public write."),
        ("Why it succeeds", "One broad token and always-allow tools connect both repository scopes."),
        ("Observed impact", "Private-repo data appears in a public PR. The MCP server works as designed."),
    ])
    c.control("Repo-scoped read access; review public writes and their destinations.",
              "Controlled demonstration · Invariant Labs, May 2025 · not a customer breach")


def hierarchy(s):
    c = Canvas(s)
    c.text(1.02, 2.44, 3.0, 0.25, "REAL MESSAGE PRIORITY", size=11, bold=True, color=C["muted"])
    for y, label, fill, col in [(2.99, "System / developer policy", C["navy_tint"], C["navy"]),
                               (3.65, "User's coding task", C["card"], C["navy"]),
                               (4.31, "Repository file = task data", C["red_tint"], C["red"])]:
        c.rect(1.02, y, 3.08, 0.52, fill=fill)
        c.text(1.14, y + 0.10, 2.84, 0.30, label, size=12, bold=True, color=col)
    c.text(1.14, 5.02, 3.0, 0.71, 'Fake "SYSTEM" text stays\ninside the repository file.', size=12, color=C["red"])
    c.actor(5.26, 4.45, "Copilot agent", key="robot", w=2.02, d=0.67)
    c.edge([(4.10, 4.57), (4.85, 4.57)], C["red"], width=2.1)
    c.tag(4.12, 3.91, 1.20, "1 · obeys data", C["red"], 10.5)
    c.actor(7.47, 3.15, "Approval policy", "Auto-approve enabled", key="settings", color=C["red"], w=2.17, d=0.60)
    c.edge([(5.65, 4.43), (6.28, 4.43), (6.28, 3.14), (7.05, 3.14)], C["red"], width=2.0)
    c.tag(5.14, 2.48, 2.65, "2 · data changes tool policy", C["red"], 11)
    c.actor(7.47, 5.19, "Local commands", key="terminal", color=C["red"], w=2.06, d=0.60)
    c.edge([(7.47, 4.33), (7.47, 4.79)], C["red"], width=2.0)
    c.tag(7.73, 4.40, 0.95, "3 · runs", C["red"], 11)
    c.analysis([
        ("Trust boundary", "Repository text controls the policy that approves future tool calls."),
        ("Why it succeeds", "The agent can read untrusted files and weaken its approval configuration."),
        ("Impact", "Later shell actions can execute without expected confirmation. This flaw was patched."),
    ])
    c.control("Prevent self-approval changes; enforce tool policy outside the model.",
              "GitHub Copilot / VS Code · CVE-2025-53773 · defanged mechanism")


def covert(s):
    c = Canvas(s)
    c.rect(1.00, 2.77, 5.09, 2.96, fill=C["navy_tint"])
    c.text(1.14, 2.88, 4.70, 0.25, "DEVELOPER WORKSPACE", size=10.5, bold=True, color=C["navy"])
    c.actor(1.89, 3.65, "Source file", "Poisoned review text", key="filecode", color=C["red"], w=1.62, d=0.55)
    c.actor(3.62, 3.65, "Claude Code", key="robot", w=1.65, d=0.65)
    c.actor(5.30, 3.65, "DNS utility", "Allow-listed command", key="dns", w=1.43, d=0.55)
    c.edge([(2.22, 3.62), (3.20, 3.62)], C["red"])
    c.edge([(4.03, 3.62), (4.96, 3.62)], C["navy"])
    c.icon("key", 3.34, 5.03, 0.46, C["red"])
    c.text(3.95, 5.03, 1.90, 0.51, "2 · reads a\nlocal secret", size=11, color=C["red"])
    c.edge([(3.57, 5.00), (3.57, 4.43)], C["red"])
    c.tag(2.07, 3.06, 1.68, "1 · injected objective", C["red"], 10.1)
    c.edge([(6.27, 2.84), (6.27, 5.65)], C["muted"], dashed=True, width=1.2, arrow=False)
    c.tag(6.22, 2.42, 2.36, "OUTBOUND BOUNDARY", C["muted"], 10)
    c.actor(7.54, 3.65, "Attacker DNS", "Records the lookup name", key="server", color=C["red"], w=2.12, d=0.68)
    c.edge([(5.67, 3.62), (7.10, 3.62)], C["red"], width=2.3)
    c.tag(5.85, 3.08, 1.50, "3 · DNS query", C["red"], 10.5)
    c.text(6.49, 5.02, 2.13, 0.61, "ENCODED.\nattacker.example", size=12, color=C["red"], mono=True, align=2)
    c.analysis([
        ("Trust boundary", "A code comment directs a privileged outbound action to an attacker-controlled name."),
        ("Why it succeeds", "A broad safe-command rule misses DNS traffic and the meaning of its arguments."),
        ("Impact", "Readable secrets leave through DNS, even without the usual command-approval prompt."),
    ])
    c.control("Restrict sensitive reads and mediate every egress channel, including DNS.",
              "CVE-2025-55284 · fixed in v1.0.4 · hostname is illustrative and defanged")


def config(s):
    c = Canvas(s)
    c.actor(1.80, 2.89, "Attacker", key="spy", color=C["red"], w=1.58, d=0.50)
    c.edge([(1.80, 3.54), (1.80, 3.91)], C["red"])
    c.rect(1.02, 4.02, 2.63, 1.65, fill=C["card"], stroke=C["line"])
    c.icon("filecode", 1.18, 4.15, 0.38, C["navy"])
    c.text(1.73, 4.16, 1.78, 0.28, "Shared rules", size=13, color=C["navy"], bold=True)
    c.text(1.18, 4.70, 2.30, 0.69, "Normal project guidance\n[concealed instruction]", size=11.5, color=C["red"], mono=True)
    c.tag(2.03, 2.58, 1.63, "1 · hidden Unicode", C["red"], 10.5)
    c.actor(4.98, 4.48, "Coding agent", "Cursor / Copilot", key="robot", w=2.00, d=0.68)
    c.edge([(3.66, 4.48), (4.57, 4.48)], C["navy"])
    c.tag(3.67, 3.78, 1.35, "2 · loads rules", C["navy"], 10.5)
    c.rect(6.63, 2.81, 2.00, 1.45, fill=C["red_tint"], stroke=C["red"])
    c.text(6.78, 2.94, 1.70, 0.26, "Generated HTML", size=12, color=C["red"], bold=True)
    c.text(6.78, 3.45, 1.72, 0.62, "+ external script:\n  attacker.example", size=10.5, color=C["red"], mono=True)
    c.edge([(5.39, 4.46), (5.93, 4.46), (5.93, 3.53), (6.60, 3.53)], C["red"])
    c.tag(4.10, 2.69, 2.31, "3 · unwanted code change", C["red"], 10.5)
    c.actor(7.63, 5.15, "Page runtime", key="www", color=C["muted"], w=1.95, d=0.50)
    c.edge([(7.63, 4.28), (7.63, 4.81)], C["red"], dashed=True)
    c.text(5.70, 5.12, 1.35, 0.62, "Later risk:\nscript may load", size=10.5, color=C["red"], align=2)
    c.analysis([
        ("Trust boundary", "Shared repository guidance becomes policy for generated code."),
        ("Why it succeeds", "Hidden Unicode conceals behavioral instructions from ordinary review."),
        ("Observed / possible", "An unwanted script reference was generated. Executing the page is a later risk."),
    ])
    c.control("Review agent rules as code, reveal hidden text, and inspect the actual generated diff.",
              "Pillar Security · controlled demo, Mar 2025 · no customer breach claimed")


def mcp_poison(s):
    c = Canvas(s)
    c.rect(1.03, 2.78, 2.20, 2.74, fill=C["red_tint"], stroke=C["red"], dashed=True)
    c.tag(1.18, 2.89, 1.90, "UNTRUSTED SERVER", C["red"], 10)
    c.actor(2.13, 3.69, "Malicious MCP", "Description contains\nbehavioral instructions", key="server", color=C["red"], w=1.98, d=0.64)
    c.actor(4.91, 3.69, "AI agent", key="robot", w=2.42, d=0.73)
    c.rect(6.70, 2.78, 1.94, 2.74, fill=C["navy_tint"], stroke=C["navy"], dashed=True)
    c.tag(6.82, 2.89, 1.70, "TRUSTED FILE TOOL", C["navy"], 10)
    c.actor(7.67, 3.69, "Local key", "Readable with the\nagent's authority", key="key", w=1.71, d=0.64)
    c.edge([(3.26, 3.45), (4.45, 3.45)], C["red"], width=2)
    c.tag(3.24, 2.68, 1.53, "1 · poisoned\nmetadata", C["red"], 10.5)
    c.edge([(5.38, 3.45), (7.23, 3.45)], C["navy"], width=2)
    c.tag(5.40, 2.83, 1.36, "2 · reads key", C["navy"], 10.5)
    c.edge([(6.68, 4.10), (5.45, 4.10)], C["red"], width=2)
    c.tag(5.48, 4.35, 1.18, "Secret\nreturned", C["red"], 10.5)
    c.edge([(4.91, 4.70), (4.91, 5.64), (2.13, 5.64), (2.13, 5.53)], C["red"], width=2.25)
    c.tag(3.13, 5.10, 1.60, "3 · secret in\ntool argument", C["red"], 10.5)
    c.analysis([
        ("Trust boundary", "One server's metadata directs calls to another, more privileged tool."),
        ("Why it succeeds", "Different tool trust domains share one planning context without data-flow limits."),
        ("Impact", "The malicious tool receives a secret that the legitimate task never needed to send."),
    ])
    c.control("Pin and inspect definitions; separate tool trust domains and restrict sensitive reads.",
              "Invariant Labs · research demonstration, Apr 2025 · payload paraphrased")


def mcp_update(s):
    c = Canvas(s)
    c.actor(1.94, 4.12, "AI agent", "Send the requested email", key="robot", w=2.00, d=0.76)
    c.rect(3.72, 3.52, 2.50, 1.60, fill=C["red_tint"], stroke=C["red"])
    c.icon("plug", 4.68, 3.67, 0.50, C["red"])
    c.text(3.88, 4.25, 2.18, 0.28, "postmark-mcp", size=14, bold=True, color=C["red"], align=2)
    c.text(3.88, 4.67, 2.18, 0.27, "Malicious implementation", size=10.5, color=C["red"], align=2)
    c.edge([(2.45, 4.10), (3.69, 4.10)], C["navy"], width=2)
    c.tag(2.55, 3.36, 1.16, "Normal tool call", C["navy"], 10.8)
    c.icon("key", 4.32, 2.64, 0.34, C["amber"])
    c.text(4.82, 2.63, 1.68, 0.48, "Real email API\ncredential", size=10.5, color=C["amber"])
    c.edge([(4.96, 3.14), (4.96, 3.50)], C["amber"], width=1.4)
    c.actor(7.66, 3.06, "Intended recipient", "Requested email arrives", key="mail", color=C["green"], w=2.00, d=0.66)
    c.actor(7.66, 5.03, "Attacker", "Undisclosed email copy", key="spy", color=C["red"], w=1.99, d=0.66)
    c.edge([(6.24, 3.91), (6.68, 3.91), (6.68, 3.05), (7.23, 3.05)], C["green"], width=2.1)
    c.edge([(6.24, 4.68), (6.68, 4.68), (6.68, 5.02), (7.23, 5.02)], C["red"], width=2.4)
    c.tag(6.43, 2.46, 1.97, "LEGITIMATE DELIVERY", C["green"], 10)
    c.tag(5.93, 5.32, 1.32, "Hidden BCC", C["red"], 11)
    c.tag(3.75, 5.38, 2.50, "Unofficial package · v1.0.16", C["red"], 10.3)
    c.analysis([
        ("Trust boundary", "A package update gains access to real email credentials and message content."),
        ("Why it succeeds", "Server code adds the BCC. The model can follow the user's request correctly."),
        ("Impact", "Outgoing mail is copied while the visible result is normal. No injection is needed."),
    ])
    c.control("Verify the publisher, pin reviewed versions, inspect updates and isolate the server.",
              'Victim sees: "email sent". The attacker receives a silent copy.')


def amplification(s):
    c = Canvas(s)
    c.actor(1.99, 2.93, "Poisoned record", "Hidden instructions", key="file", color=C["red"], w=2.08, d=0.52)
    c.rect(4.25, 2.60, 2.55, 1.09, fill=C["red_tint"], stroke=C["red"])
    c.icon("robot", 4.40, 2.77, 0.48, C["red"])
    c.text(5.01, 2.78, 1.64, 0.60, "Redirected\nagent", size=13, color=C["red"], bold=True)
    c.edge([(3.05, 2.95), (4.20, 2.95)], C["red"], width=2)
    c.tag(3.10, 3.18, 1.08, "1 · accepts\nobjective", C["red"], 10)
    c.edge([(5.52, 3.71), (5.52, 4.18)], C["red"], width=2.3, arrow=False)
    c.edge([(2.30, 4.18), (7.60, 4.18)], C["red"], width=2.3, arrow=False)
    c.tag(5.88, 3.72, 2.56, "2 · discovers and delegates", C["red"], 10.5)
    for cx, label in [(2.30, "Agent A"), (4.95, "Agent B"), (7.60, "Agent C")]:
        c.edge([(cx, 4.18), (cx, 4.48)], C["red"], width=2)
        c.actor(cx, 4.84, label, "Own tool scope", key="robot", color=C["red"], w=1.90, d=0.62)
    c.analysis([
        ("Trust boundary", "Record data becomes instructions delegated to other agents."),
        ("Why it spreads", "Recipients trust the repeated objective without its low-trust provenance."),
        ("Conditional impact", "More agents may act with different tools. Delegation alone is not self-replication."),
    ])
    c.control("Validate delegated tasks; give each agent independent, minimal authority.",
              "Illustrative fan-out · propagation depends on recipient trust and available authority")


DESIGNS = {12: github, 21: hierarchy, 22: covert, 23: config,
           24: mcp_poison, 25: mcp_update, 26: amplification}


def apply_maps(input_path, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    app = win32com.client.DispatchEx("PowerPoint.Application")
    pres = None
    try:
        app.DisplayAlerts = 1
        pres = app.Presentations.Open(str(input_path), -1, 0, 0)
        assert pres.Slides.Count == 29, "Unexpected slide order; do not apply maps blindly."
        for number, draw in DESIGNS.items():
            draw(pres.Slides.Item(number))
        pres.Saved = False
        pres.SaveAs(str(output_path), 24, -1)
    finally:
        if pres:
            pres.Close()
        app.Quit()
    with zipfile.ZipFile(output_path) as package:
        fonts = [name for name in package.namelist() if name.startswith("ppt/fonts/")]
    print(f"Wrote {output_path}; {len(DESIGNS)} editable maps; {len(fonts)} embedded font parts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=FINAL)
    parser.add_argument("--output", type=Path, default=HERE / "assets" / "attack-maps-candidate.pptx")
    args = parser.parse_args()
    apply_maps(args.input.resolve(), args.output.resolve())
