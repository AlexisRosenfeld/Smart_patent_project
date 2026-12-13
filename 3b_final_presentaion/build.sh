#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
python3 build_evidence.py > build/evidence_stdout.json
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build final_presentation.tex > build/compile_stdout.txt 2>&1
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build final_presentation.tex > build/compile_stdout.txt 2>&1
cp build/final_presentation.pdf final_presentation.pdf
printf 'Created final_presentation.pdf\n'
