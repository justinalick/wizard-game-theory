#!/bin/sh
# Rebuild the PDF edition of the paper from paper.md and appendix.md.
# Needs python3 with matplotlib, pandoc 3 and pdflatex (TeX Live with lmodern, booktabs, microtype, needspace, newunicodechar).
# Without pandoc: build/wizard.tex and the two figure PDFs are included, so "cd build && pdflatex wizard.tex" (three times) is enough.
set -e
cd "$(dirname "$0")"
python3 make_figures.py
python3 build_pdf.py
cd build
for k in 1 2 3; do
  pdflatex -interaction=nonstopmode -halt-on-error wizard.tex > compile.log
done
cp wizard.pdf ../../wizard-game-theory.pdf
echo "wrote $(cd ../.. && pwd)/wizard-game-theory.pdf ($(pdfinfo wizard.pdf | awk '/^Pages/ {print $2}') pages)"
