# Phase C — Certified Trust-Regime Statement (skeleton, to be filled when Phase B sieve section lands)

## Current state of evidence (from completed phases)

**E1. Sensitivity map (Phase A, complete, 12 schemes, 668+ logged runs).**
- All-knob spread of best-attack cost: 96 bits (Kyber512) … 3082 bits (Frodo1344).
- Modern gate-model-family spread: 15–45 bits.
- For EVERY scheme, at least one legitimate knob setting puts the best-attack estimate BELOW the NIST category threshold (margins −18 to −102 bits under those settings).
- Estimator is deterministic; no seed/tolerance API; four defects documented (RC.Kyber dual drop + silent swallow + EJK20 crash + MATZOV naming trap).

**E2. Non-sieve adjudication (Phase B, interim).**
- In the classical-dual regime at n≤80, M1 (independence/Gaussian) and M2 (Ducas–Pulles) coincide to ~0.1% and both pass KS tests (20 seeds/point, z-std median 1.0).
- ⇒ In this regime, model choice is immaterial: the estimator's default assumption is empirically indistinguishable from the corrected one. That is itself a trust statement: "classical-dual regime: safe, model-independent at our power".

**E3. Sieve adjudication (Phase B, running).** g6k builds on arm64 (documented patches); grid at n≤70 sieve-sampled vectors to measure empirical variance vs M1/M2 predictions where they diverge.

## Candidate trust-regime statement (to finalize after E3)
Form: "For scheme class S, attack family F, dimension n, and cost model C, estimator output X carries quantified uncertainty U and is trustworthy under assumptions A."
Draft regimes:
1. **Classical-dual regime (measured):** model choice immaterial (E2). Uncertainty dominated by reduction-quality differences, not score distribution.
2. **Sieve-dual regime (pending E3):** if M1 fails & M2 holds → the estimator's default dual_hybrid (MATZOV path) is UNVALIDATED in this regime; trust requires switching the success-probability model; quantify the bit-level correction at production dims via calibrated extrapolation (label: extrapolation).
3. **Cost-model axis (measured):** the dominant uncertainty is the reduction-cost model (96+ bits), NOT the probability model — so any single-number security claim must carry the cost-model interval, not a point estimate.
4. **Kyber-512 verdict (synthesis):** with intervals instead of points: estimator-default knobs give 2^139.7–2^146.8 across modern models — straddling 2^143; under the D-P-corrected probability model (if E3 confirms) the interval shifts by X bits (to fill).

## Falsification status
- H1: confirmed (spread ≫ 1 bit everywhere).
- H2: adjudication moved to sieve regime; non-sieve regime yields a valid negative (models coincide) — report as such.
- H3: statement structurally derivable from E1+E2+(E3); final wording after E3.

## Paper skeleton (target format: IACR 30pp single-column)
1. Title: "How Much Can You Trust Your Estimator? Quantified Trust Regimes for Concrete Lattice Security"
2. Abstract: the straddle result, the regime map, the defects.
3. Introduction: the Kyber-512 dispute; why point estimates mislead.
4. Preliminaries: LWE, cost models, the estimator.
5. The audit methodology (knob registry, logging, determinism study).
6. H1: sensitivity map (12 schemes; tables; defects found).
7. H2: adjudication experiments (classical + sieve regimes).
8. H3: trust-regime statement + Kyber-512 case study.
9. Related work (hs-pqc note, D–P, Li–Zheng, Carrier et al., NIST FAQ, DJB).
10. Limitations (no quantum-cost adjudication; surrogate for Hawk; n≤80 reach).
11. Artifact appendix.
