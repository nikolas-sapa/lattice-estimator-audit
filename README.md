# How Much Can You Trust Your Estimator?

**An audit of concrete lattice security estimates — artifact repository.**

This repository contains the full artifact of a study of the de-facto standard
tool used to certify the concrete security of lattice-based cryptography
(the [`malb/lattice-estimator`](https://github.com/malb/lattice-estimator)).

## The result in one paragraph

Concrete security estimates for post-quantum schemes are reported as single
numbers (e.g. "ML-KEM-512 costs 2^142.2 to break"). We audited what those
numbers actually certify. Across **12 NIST / NIST-adjacent parameter sets**
(ML-KEM, ML-DSA, FrodoKEM, NTRU-HRSS, Hawk), varying only the estimator's
*internal, legitimate* modeling choices moves the best-attack estimate by
**6.7–35.4 bits** — comparable to entire claimed security margins. For the
flagship case (Kyber-512 vs. NIST Category 1, threshold 2^143), the certified
interval under defensible cost models is **[2^140.2, 2^146.8]**: the claim
"Kyber-512 meets Category 1" is *not decidable from point estimates*, and any
dual-attack claim below 2^140.2 fails experimentally validated success
conditions. We further validate, in a within-db experimental design, that the
recently published corrected score-prediction models (Ducas–Pulles
CRYPTO 2023 / J. Cryptol. 2026; Li–Zheng 2026) match practice to **2.5%**
where the classical independence heuristic fails by ~11×, and map exactly
where the estimator's default assumptions are safe, optimistic, or unusable.

## Repository layout

| Path | Contents |
|---|---|
| `paper/main.tex`, `paper/main.pdf` | the paper (IACR format, 22 pp); every number carries a `source:` comment pointing into this artifact |
| `trust/` | **Phase A**: full-knob sensitivity harness + 12-scheme results (`SENSITIVITY.md`, per-scheme JSONs, append-only run log) |
| `trust/kyber_verdict.md` | **the quantified Kyber-512 verdict** + `kyber_verdict_numbers.json` |
| `dualattacks/` | **Phase B**: pre-registered adjudication of dual-attack score-prediction models — grids, within-db variance decomposition, repetition-regime test, robust statistics; `VALIDITY.md` is the results + regime map |
| `dualattacks/g6k-build.sh`, `dualattacks/g6k-patches/` | reproducible Apple-Silicon (arm64) build of the g6k sieve |
| `PHASE-B-SPEC.md` | the **pre-registration**, including all dated amendments — including the retraction of our own initial headline claim when the correct models explained it |
| `PHASE-C-SYNTHESIS.md` | the trust-regime framework statement |
| `SCORECARD.md` | the honest self-assessment (updated after adversarial review) |
| `upstream/` | the defect report filed upstream ([issue #255](https://github.com/malb/lattice-estimator/issues/255)) |

## Headline findings

1. **Estimates are intervals, not points.** Defensible-model-choice spread of
   6.7–35.4 bits over 12 schemes; single-number security claims are not
   certified by the tool alone.
2. **Kyber-512 / Category 1 is undecidable at point-estimate level.**
   Certified interval [2^140.2, 2^146.8] vs. threshold 2^143.
3. **The corrected covariance models are right.** Within-db experiments:
   measured/predicted = 1.025 for the Ducas–Pulles/Li–Zheng variance vs. ~0.09
   for the independence heuristic at the strong-signal point; cross-vector
   covariance carries 89–91% of the score variance.
4. **Repetition doesn't rescue the independence model.** Per-shot success
   overestimated up to 1.5×; at Kyber-scale candidate counts SNR saturates at
   1/√K — no vector budget or repetition count recovers the predicted margin.
5. **A live defect**: `RC.Kyber` cannot cost dual attacks;
   `LWE.estimate(..., red_cost_model=RC.Kyber)` silently omits dual attacks
   from its summary (fixed? see [issue #255](https://github.com/malb/lattice-estimator/issues/255)).

## Reproducing

All experiments run on a single Apple-Silicon laptop (M3, 12 cores; worker
caps and `nice` documented). Requirements: Python 3.11+ with
[`fpylll`](https://github.com/fplll/fpylll), OR-Tools, numpy/scipy, and the
estimator itself (pinned commit; vendored path conventions in
`ENVIRONMENT.md`). Every experiment is one command:

```bash
# sensitivity audit (one scheme)
./venv/bin/python -m trust.run_sweep --scheme Kyber512        # see trust/
# dual-attack grids (non-sieve / sieve / within-db / repetition)
./venv/bin/python -m dualattacks.run_grid
./run_sieve_chunk.sh        # 4-worker, niced; skip-if-done checkpointing
./venv/bin/python -m dualattacks.run_within_db
./venv/bin/python -m dualattacks.run_repetition
# recompute all paper tables from committed logs
./venv/bin/python -m dualattacks.analyze_robust && \
./venv/bin/python -m dualattacks.analyze_defensible && \
./venv/bin/python -m dualattacks.analyze_kyber_verdict
```

Per-run JSON records carry seed, solver/library versions, and machine profile;
failed runs are logged, never imputed.

## Methodology notes (read before citing)

- The study is **pre-registered** (`PHASE-B-SPEC.md`); amendments are dated
  and include a retraction of an initial claim after the correct prior model
  was implemented (Amendment 3). Cite the *final* numbers only.
- Experimental scale is n ≤ 70 (sieve) / n ≤ 80 (BKZ); Kyber-scale conclusions
  rest on models validated at those scales and extrapolated — this is labeled
  as extrapolation in the paper (§ Limitations).
- The Hawk numbers use a documented q-ary surrogate (the estimator cannot
  express LIP directly).

## Citation

See `CITATION.cff`. Artifact: `github.com/nikolas-sapa/lattice-estimator-audit`.

## License

MIT (see `LICENSE`).
