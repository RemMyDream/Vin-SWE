# Chapter 9 Lab · Can An ship?

Work through Sections 1–4 to decide whether An, Acme's AI coding agent, can ship its next release. Use the evidence from each section to explain your final **SHIP / HOLD** verdict.

1. Download [Chapter9_Lab.ipynb](Chapter9_Lab.ipynb) (or use the Canvas link). In [Google Colab](https://colab.research.google.com) choose *File → Upload notebook*, then *File → Save a copy in Drive*. (Or open it in Jupyter with Python 3.10+.)
2. Run the **Setup** cell once, then work top to bottom. Cells marked **Your turn** are yours to edit; text cells with ✍️ hold your answers.
3. **Submit** the notebook with outputs and answers (*File → Download → .ipynb*). After class: two CI screenshots (Section 4.3) and the verification log with your AI coding agent (sign-off section).

Everything runs offline with fake secrets and reserved `.example` domains, except Break An (Section 3.4), which sends tickets to Colab's built-in Gemini, and the dependency audit (Section 4.2), which contacts PyPI. Outside Colab, Break An switches to a backup toy An; offline, the audit falls back to results recorded on 6 Dec 2026 and says so.
