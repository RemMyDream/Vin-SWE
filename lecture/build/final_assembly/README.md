# Final deck assembly (Parts 1-4)

How `lecture/COMP5320_Agentic_Security.pptx` was assembled on 2026-12-06. Paths inside the scripts point at a
temporary build folder; adjust them before re-running.

1. `render_p3.py` - renders the Part 3 HTML deck (origin/lecture/part3, `part 3/COMP5320_Ch9_M3_Slides.html`)
   with Edge headless at 3840x2160, retitles sections `3.N ·`, puts the global slide number in the footer,
   and saves 2880x1620 JPEGs. HTML slides 1 (cover) and 21 (thank-you) are dropped.
2. `make_p3_deck.py` - one full-bleed picture slide per HTML slide; speaker notes from
   `part 3/COMP5320_Ch9_M3_Script.md`.
3. `make_p4_deck.py` - scales Part 4 (origin/cuong, Google-Slides size 10x5.625 in) by 4/3 at XML level and
   fixes the pip-audit numbers on slide 37 and the `if: always()` artifact upload on slide 38.
4. `assemble.ps1` - PowerPoint COM: Part 3 divider (copy of the Part 2 divider), inserts Part 3 and Part 4.
5. `postprocess.py` - cover roster, four-part overview, divider text and notes, reference labels, relinks
   Part 4 slides to the deck's "Title Only" layout, renumbers slides.
