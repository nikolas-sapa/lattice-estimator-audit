# Project Spec — "Trust Regimes for Concrete Lattice Security Estimation"
**Status:** research question selected 2026-12-24 after two novelty gates (C1: BLOCKED — see agent-reports; C2: PARTIAL — this project targets the open remainder).

## Research question
Under which regimes can the outputs of the de-facto standard lattice security estimator (malb/lattice-estimator) be trusted, and what is the quantified uncertainty attached to the concrete-security claims of ML-KEM, ML-DSA, FrodoKEM, NTRU, and Hawk?

## Original claims (hypotheses — each has a falsifier)
- **H1 (sensitivity):** The estimator's output for a fixed parameter set varies by a quantifiable margin depending on internal modeling choices (SVP cost model, memory model, NN-search model, success-probability integrals, BKZ simulator, optimizer ranges/steps). We will produce the first *full-knob* sensitivity map including optimizer-seed variance, covering ML-KEM, ML-DSA, FrodoKEM, NTRU, Hawk. *Falsifier:* total spread across all knobs < 1 bit for all parameter sets → no meaningful sensitivity result.
- **H2 (head-to-head):** At matched moderate dimensions, the MATZOV-FFT-style success-probability heuristic and the Ducas–Pulles score-prediction model (ePrint 2023/1850) make divergent predictions; controlled experiments decide which matches measured distinguisher behavior, expressed as an estimator-input validity map. *Falsifier:* the two models agree within measurement error in all reachable regimes → no adjudication possible at our scale.
- **H3 (trust regimes, the headline):** A certified statement of the form "estimator output X for scheme S is trustworthy under assumptions A with quantified uncertainty U" is publishable and resolves/approaches the Kyber-512 dispute (NIST FAQ vs. MATZOV vs. Ducas–Pulles vs. Carrier et al.). *Falsifier:* no defensible regime statement is derivable from H1+H2 evidence.

## Prior art that must be cited and differentiated
- hs-pqc (Cho) 2026 research note + malb/lattice-estimator issue #219: ζ/t grid artifacts (0.60/0.81/1.19 bits on ML-KEM), call-path sensitivity (5.9–15.2 bits). Non-archival; we extend to all knobs, seed variance, Frodo/Hawk.
- Ducas–Pulles ePrint 2023/302 (CRYPTO 2023) + 2023/1850 (J. Cryptol 2026): refute independence heuristic; validate their own score model. We do estimator-level adjudication head-to-head.
- Li–Zheng ePrint 2026/1048: covariance-based unified score model, benchmarks vs D–P. We are an estimator audit, not a fourth model.
- Carrier et al. ePrint 2022/1750 (CRYPTO 2025): attack-scale validation for their variant.
- Wenger et al. IEEE S&P 2025 (ePrint 2024/1229): sparse-secret benchmarks. Karenin et al. 2025/1002. Albrecht et al. 2018/331: cost-model comparison (pre-MATZOV, no optimizer/variance study).

## Method outline
- Phase A: fork/vendor the estimator; build an experiment harness that sweeps each knob independently and jointly; define seed-perturbation machinery (multistart, numeric tolerance flips, grid refinement); run over ML-KEM-512/768/1024, ML-DSA-44/65/87, FrodoKEM-640/976/1344, NTRU-HRSS, Hawk-512/1024. Output: sensitivity map tables + artifact.
- Phase B: implement small/moderate-dimension dual-attack distinguisher experiments (fpylll/g6k; dims ≤ ~100 on this machine) at points where MATZOV-FFT and D–P predictions diverge maximally; pre-registered experiment grid; measure; build validity map.
- Phase C: synthesize the certified trust-regime statement; apply to Kyber-512 dispute; quantify the honest margin.

## Constraints
- Single MacBook (M-series). Sieving experiments capped at dimensions that fit RAM (~≤100 for g6k comfort); larger dims only via published data reuse.
- No fabricated numbers: every measured point logged with seed, version, machine profile.

## Deliverable mapping (mission §13)
E (contribution) = H1 map + H2 validity map + H3 statement; F = auto-dl → estimator-trust repo; G = paper (target: ToSC/TCC-class venue; venue TBD by user); H = adversarial review pass.
