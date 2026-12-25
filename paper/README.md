# paper/ — "How Much Can You Trust Your Estimator? An Audit of Concrete Lattice Security Estimates"

`main.tex` — complete paper, IACR single-column format.

## Compiling

The file targets the **IACR Communications in Cryptography** (`iacrcc`)
single-column class. Two build paths:

### With the iacrcc class installed
Replace the `\documentclass[11pt]{article}` line (see the FORMAT NOTE
comment at the top of `main.tex`) with

```latex
\documentclass[iacrcc]{iacrcc}
```

delete the `\usepackage{geometry}` line and the `\pagestyle{fancy}` /
`\fancyhdr` block, and compile:

```sh
pdflatex main && pdflatex main && pdflatex main
```

(three passes for the longtable/table cross-references).

### Without the class (default, as shipped)
The file compiles as-is with plain `article` + `geometry` + `fancyhdr`
emulating the single-column layout:

```sh
pdflatex main && pdflatex main && pdflatex main
```

Requires: a reasonably current TeX Live (packages used: `amsmath`,
`amssymb`, `amsthm`, `booktabs`, `microtype`, `hyperref`, `enumitem`,
`longtable`, `array`, `fancyhdr`). No BibTeX pass — the bibliography is
a hand-maintained `thebibliography` whose every entry carries a comment
pinning it to a repository file.

## Traceability convention

Every numeric claim in `main.tex` carries a LaTeX comment immediately at
or above it naming the source file(s), e.g.

```latex
% source: trust/kyber_verdict.md §3; kyber_verdict_numbers.json
```

Unverifiable bibliographic details are marked `\todocheck{...}`
(rendered as a TODO-CHECK footnote); author placeholders are
`\todoauthor`. Grep before submission:

```sh
grep -n "TODO-CHECK\|TODO-AUTHOR" main.tex
```

## Known discrepancies between the paper and the repo's prose docs

- `dualattacks/VALIDITY.md` §6 states "2 predicted vs 4 needed"
  repetitions at the full-db/256-candidate cell; the committed per-db
  records (`dualattacks/results/repetition_strong.json`,
  `reps_hat`/`reps_M1` at `m=10080, T_cand=256`) give medians 5 vs 3
  (per-db 5–6 vs 2–3). The paper reports the JSON-derived medians.
- `PHASE-C-SYNTHESIS.md` Claim 1 states defensible/modern-family
  spreads of "15–45 bits"; the machine-readable recomputation
  (`dualattacks/results/defensible_sensitivity.json`) gives
  6.74–35.43 bits. The paper reports the JSON values.
- `dualattacks/run_repetition.py`'s docstring says the Gaussian-model
  success Monte-Carlo uses 10^6 draws; the code default and the call
  used is `n_mc=200_000`, seed 12345. The paper states the code value.

## Source-data map (which repo file backs which paper section)

| Paper section | Primary sources |
|---|---|
| 1 Abstract / 2 Intro | PHASE-C-SYNTHESIS.md (+Amendment 5), agent-reports/trackB-landscape.md, 01-feasibility-report.md |
| 3 Preliminaries | dualattacks/predictions.py, VALIDITY.md §2–3, trust/knobs.py, trust/kyber_verdict.md, ENVIRONMENT.md |
| 4 Methodology | trust/knobs.py, trust/harness.py, trust/run_sweep.py, trust/SENSITIVITY.md, trust/kyber_verdict.md §1 |
| 5 Sensitivity | trust/SENSITIVITY.md, dualattacks/results/defensible_sensitivity.json |
| 6 Validation | dualattacks/VALIDITY.md, predictions.py, run_within_db.py, results/within_db_*.json, results/robust_stats.json, PHASE-B-SPEC.md |
| 7 Repetition | VALIDITY.md §6, run_repetition.py, results/repetition_*.json, fix_repetition_models.py |
| 8 Verdict | trust/kyber_verdict.md, results/kyber_verdict_numbers.json, analyze_kyber_verdict.py |
| 9 Defects | PHASE-C-SYNTHESIS.md Claim 4, upstream/RC-Kyber-bug-report.md, SENSITIVITY.md failed-run lists |
| 10 Trust regimes | PHASE-C-SYNTHESIS.md (as amended), VALIDITY.md §8 |
| 11 Related work | PROJECT-SPEC.md prior-art list, trackB-landscape.md, VALIDITY.md §9.6 |
| 12 Limitations | PHASE-C-SYNTHESIS.md "does NOT claim", VALIDITY.md §9, SENSITIVITY.md caveats, kyber_verdict.md §5 |
| App. A Artifact | repo layout, run_*.sh drivers, script CLIs, seed constants in the scripts |
