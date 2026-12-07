# English graduation report

The report follows the faculty template (A4, Times New Roman 13, margins 2 / 2 / 3 / 1.5 cm) with the five startup-oriented chapters.
Sources are Markdown files in `chapters/`, references in `refs/`, figures in `figures/`; `BRIEF.md` lists the outline and the Markdown subset the builder understands.

Build (standard-library Python, Microsoft Word on Windows for fields and PDF):

```powershell
$env:PYTHONIOENCODING = 'utf-8'
python docs/thesis-en/build.py --word
```

Outputs go to `docs/thesis-en/build/` (ignored by Git): `Lexora-Graduation-Report.docx` and `.pdf`.
Without `--word` only the raw DOCX is written; open it in Word and update all fields to fill the tables of contents.

Figures are drawn in `figures-src/figures.html` and rendered with headless Chrome:

```powershell
node docs/thesis-en/figures-src/render.cjs            # all figures
node docs/thesis-en/figures-src/render.cjs chart-rq3  # one figure
```

Every number in the report comes from `docs/results/ket-qua-rq-2026-12-05.md`; remaining `[[TBD: ...]]` markers are printed by the build.
