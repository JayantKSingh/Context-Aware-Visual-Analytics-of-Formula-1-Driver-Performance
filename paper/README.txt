Compilation Instructions for main.tex
====================================

Prerequisites:
- A standard LaTeX distribution with pdflatex and bibtex (e.g., MiKTeX or TeX Live).
- Compile from inside the `paper/` folder so relative image paths (`../figures/*.png`) resolve properly.

Commands (Windows PowerShell / Command Prompt / Linux):
-------------------------------------------------------
cd paper
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex

Notes:
- The first `pdflatex` pass builds `.aux` entries for citations and figure labels.
- `bibtex main` resolves references from `paper/references.bib`.
- The final two `pdflatex` passes resolve all cross-references (`\ref`, `\cite`) and produce `paper/main.pdf`.
