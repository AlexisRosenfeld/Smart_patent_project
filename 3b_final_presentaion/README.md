# Final presentation — Smart Patent

**10 slides in English, designed for a 10-minute presentation.**

- `final_presentation.pdf`: projection version.
- `final_presentation.tex`: editable Beamer source, with timed `\note{...}` speaker cues and source references for every slide.
- `speaker_notes.txt`: convenient reading copy of those notes, including calculation definitions and limitations.
- `intermediate_presentation.tex` and `img/`: unchanged copy of the original intermediate presentation and its images. The actual source filename in the repository is `intermediate_presentation.tex` (the requested `intermediate_presentaiton.tex` does not exist).
- `assets/`: editable TikZ/PGFPlots charts, calculation tables, evidence summary and SHA-256 source manifest.
- `build_evidence.py`: deterministic analysis of the existing CSV results. Does not run models or call an LLM.
- `build/` and `reference/`: compilation and visual-review files.

The original Beamer `default` theme, `seahorse` palette, Computer Modern sans-serif typography and 4:3 format are retained. Diagrams and charts are editable in LaTeX. Slide 1 combines introduction and motivation to stay within ten slides.

## Build

From this directory:

```sh
sh build.sh
```

Requires Python 3 (standard library only for evidence calculations), pdfLaTeX, Beamer, TikZ and PGFPlots. The script reads datasets in the parent repository and writes only inside this directory. After modifying a figure manually, remember that `build_evidence.py` regenerates its chart files.

Optional visual rendering:

```sh
python3 -m pip install --target build/python_deps pymupdf pillow
python3 render_check.py
```

The review script uses PyMuPDF and Pillow. Rendering dependencies are optional and were removed after visual verification to keep the delivered directory small. Compilation itself does not need them.

## Evidence and interpretation

- Retrieval plots use the saved `embedding_accuracy_overall.csv`. Macro averages give each of the four evaluation sets equal weight and exclude negatives. The 99.2% result is source recovery on synthetic positive queries, not exhaustive recall over real prior art.
- The three response files contain the exact same 400 query keys. Three generators and three configurations yield 3,600 saved answers.
- Slide 8 is a **new deterministic diagnostic of saved outputs**, not a new model experiment. It counts answers containing an EP identifier with the pattern `EP[- ]?(seven digits)`. An ID may occur in a refusal, so this is not a hallucination, correctness or faithfulness score. Negative labels themselves still require expert validation.
- The threshold diagnostic checks the maximum saved cosine score. At a cutoff of 0.3, all context disappears for 64/80 unrelated negatives and 0/80 related negatives. The code then requests a general answer rather than strict abstention.
- **Gargas:** no implementation or score export was found in the supplied repository. The prototype references Ragas, but its saved judge execution was interrupted. Slides 7–8 therefore show the documented RAG configurations and response diagnostics, explicitly without claiming Gargas/Ragas quality scores. Actual Gargas exports would be needed to replace this analysis with that framework's evaluation.
- No controlled cost, latency, frontier-model comparison or fine-tuning improvement is claimed. Infrastructure settings are reported as configurations, not measured speedups.
- The notes discuss the negative result for PatEmbed, model-size trade-offs, candidate negatives and the limits of synthetic source recovery.

## Speaking time

Slides 1–10: 50, 55, 55, 65, 65, 65, 70, 80, 50 and 45 seconds respectively: **600 seconds total**. These are suggested timings, not assigned individual contributions.

All created or modified project files are inside `3b_final_presentaion`. No Git command was used.
