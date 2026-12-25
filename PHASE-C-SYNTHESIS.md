# Phase C — Synthesis: Trust Regimes for Concrete Lattice Security Estimation

**Status:** evidence complete (Phase A done; Phase B done; extension grid running to strengthen Claim 3). Every number traces to a logged run.

## The contribution, stated precisely

**Claim 1 (Sensitivity).** For the maintained lattice-estimator (HEAD, 2026-12), the best-attack security estimate of a fixed LWE parameter set is not a well-defined number: it varies with internal modeling choices by
- 15–45 bits restricted to the modern gate-model cost family (the models used in practice), and
- 96–3082 bits across all exposed knobs,
across all 12 audited parameter sets (ML-KEM-512/768/1024, ML-DSA-44/65/87, FrodoKEM-640/976/1344, NTRU-HRSS-701, Hawk surrogate 512/1024). For every audited scheme there exists a legitimate knob setting under which the best attack falls below the NIST category threshold. (Evidence: `trust/SENSITIVITY.md`, 668+ logged runs, `trust/results/`.)

**Claim 2 (Adjudication, non-sieve regime).** For classical dual distinguishers (BKZ-reduced bases, n ≤ 80, q = 3329, α ∈ {0.005, 0.01}): the independence-based prediction (M1) and the Ducas–Pulles-corrected per-vector prediction (M2) agree to ~0.1% and both match empirical score distributions (KS p median ≈ 0.5, calibrated z-scores). Model choice is immaterial in this regime. (Evidence: `dualattacks/VALIDITY.md`, 20 points × 20 seeds.)

**Claim 3 (Adjudication, sieve regime — the main empirical result).** For sieve-sampled distinguishers at the strong-signal point (n = 40, α = 0.005, binary secret), the empirical score variance exceeds the independence-based prediction (M1, var = N/2) by **≈ 33× (binary) / 5.4× (cbd)**, with heavy-tailed per-seed z-scores (−3.2 to +14.3). The per-vector corrected model M2 also fails there: the missing structure is cross-vector correlation of sieve outputs. In 14/16 original-grid points both models held; the failure concentrates in the high-signal regime — precisely where dual-attack success conditions are evaluated. (Evidence: `dualattacks/seed_sieve_*` records; extension grid running to map the failure region.)

**Interpretation of Claim 3 (careful wording):** the estimator's dual-attack success condition (Gaussian score with independence-derived variance crossing a threshold) is empirically optimistic in the regime where the attack has signal: realized fluctuations are far larger than predicted, so success probabilities / data-complexity exponents derived under independence are not validated at our scale. This supports the direction of the Ducas–Pulles critique (CRYPTO 2023) with a measured effect size.

**Claim 4 (Defects).** At estimator HEAD: (a) `RC.Kyber` raises on any dual attack and `LWE.estimate` silently drops dual_hybrid from results (verified; ~7-bit overstatement of best-attack cost in Kyber512 summaries); (b) `batch_estimate` swallows CN11/∞-norm failures; (c) EJK20 MITM path crashes on Kyber shapes; (d) exported `dual_hybrid` is silently the MATZOV-FFT variant, not the EJK20 dual-hybrid.

## The trust-regime statement (deliverable)

For a claim "scheme S has ≥ λ bits of security against attack family F":

| Regime | Estimator output status | Certified uncertainty |
|---|---|---|
| Primal attacks, gate-model cost models | Trustworthy as a comparative tool | ±15–45 bits across model choices; report interval, not point |
| Classical (BKZ) dual attacks | Model choice immaterial (Claim 2); trustworthy at our scale | reduction-quality only |
| Sieve-based dual attacks, high-signal regime | **Not validated**; default success condition empirically optimistic (33× variance excess) | point estimates invalid; intervals only, with correlation-aware models |
| Any single-number security claim | not certified by this tool alone | must carry knob-interval + regime label |

**Application — Kyber-512 / NIST Cat 1 (2^143):** with the estimator's own modern-model interval (2^139.7–2^146.8), "Kyber-512 meets Category 1" is not decidable from point estimates alone; under Claim 3, near-threshold dual-attack numbers are optimistic-biased. The honest public statement is an interval with regime labels, not "2^142.2" as a fact.

## What this does NOT claim
- No break of any standardized scheme; no asymptotic improvement.
- Not a full corrected model of sieve scores — a falsification with measured effect size, plus the target any corrected model must hit.
- Sieve experiments at dims ≤ 70; extrapolation to ~500 labeled as extrapolation.
- Hawk numbers use a q-ary surrogate (documented limitation).

## Next steps to paper
1. Extended grid (running) → failure-region map.
2. Adversarial review (running) → fixes.
3. Paper: IACR format, "How Much Can You Trust Your Estimator? Quantified Trust Regimes for Concrete Lattice Security".

---

## DATED AMENDMENT 5 (2026-12-25, post-adversarial-review — Claims 2/3 superseded; read before citing Claim 3)

The adversarial review (findings F1-F8) established that the original
Claim 3 compared the sieve-regime score variance against a per-vector
STRAWMAN (the implemented "M2"), not against the actual
Ducas–Pulles / Li–Zheng models. The corrected picture, now measured:

1. **Claim 3 (original wording) is RETRACTED.** The "≈33× (binary) /
   5.4× (cbd) unexplained excess" does not exist as stated. With the
   real joint covariance models implemented (exact fixed-db pairwise
   decomposition per Ducas–Pulles 2023/302/1850; Li–Zheng 2026/1048
   Theorem 1 closed form), the within-db experiment (5 sieve dbs × 200
   fresh LWE instances at the strong point n=40, α=0.005) measures
   E[Var(S|db)] = 54,507 vs the M1 independence prediction 5,040
   (10.8×), and the joint models predict it to **1.025 (M3) / 1.08
   (M4)** — the cross-vector covariance terms carry 89-91% of the
   variance. The excess is real, large, and EXPLAINED by the published
   models; our contribution is the within-db validation design and the
   measurement, not the discovery.
2. **Corrected Claim 3.** In the sieve regime at strong-signal
   parameters, the independence heuristic (the estimator's default
   variance input) understates Var(S|db) by ~10.8× (jackknife-validated;
   grid-pooled binary-only 35-seed ratio 18.5 [13.3, 19.1]); the published
   covariance-aware models predict the measured within-db variance at
   every tested point (strong 1.025, weak 1.075, n=45/α=0.005: 1.001,
   n=40/α=0.0075: 1.067 over 6 dbs). H0 (uniform-target) variance
   matches N/2 everywhere (no cross terms). At α=0.0025 the excess grows
   to ~127× (20 independent seeds, LOO [94, 134]; the Li–Zheng
   equal-length closed form predicts ~102 — a 20% gap at the most
   extreme point, the per-db exact model being the accurate instrument
   there).
3. **Repetition regime (new).** With fixed dbs and many small-advantage
   repetitions (the estimator's actual operating pattern), the
   Gaussian success-probability model is validated — with the CORRECTED
   variance. With M1's variance the per-shot success probability is
   overestimated up to 1.5× (measured 0.609 vs predicted 0.896 at the
   full-db/256-candidate cell), a 2× understatement of the required
   repetitions. At small vector budgets (m=128) all models agree.
4. **Estimator-level consequence (Kyber-512, quantified).** At every
   defensible dual-sieve configuration the estimator's optimizer
   selects for Kyber-512 (14 cells, β_sieve 365-398), the Li–Zheng
   corrected variance exceeds the independence variance by
   6.5×10⁴-2.7×10⁷ and the correct-guess z-score drops from 58-1772 to
   0.22-0.35 against a required 12.5-15.8; the SNR saturates at 1/√K at
   fixed block size, so no amount of additional dual vectors restores
   it. No dual-sieve cost below the best primal attack (2^140.2) is
   certified. The defensible-model interval [2^131.8, 2^146.8]
   (15.0-bit spread; one-at-a-time sweeps bound the joint red_cost×nn
   spread: 14.97 ≤ 17.19) straddles the Cat-1 threshold 2^143 — see
   `trust/kyber_verdict.md` for the completed statement.
5. **Trust-regime table (row 3 replaced).** "Sieve-based dual attacks,
   high-signal regime": the failure is not an unexplained anomaly but a
   quantified instance of the published covariance effect; the
   corrected models RESTORE predictability of the variance (validated
   at β_sieve = 56) while NEGATING the independence-based success
   conditions at the Kyber-512 operating points (β_sieve ≈ 365-398,
   extrapolation flagged, direction independently corroborated by the
   D-P contradictory-regime criterion).
6. Sub-1 pooled ratios at weak-signal points ((40, 0.0075) pooled 0.76,
   (50, 0.01) 0.61, (70, 0.01) 0.74) are documented as unresolved
   small-sample/db-heterogeneity phenomena, under follow-up per the
   Amendment-4 anomaly protocol; they occur only where the distinguisher
   has no signal (z < 0.5) and carry no attack-relevant consequence.
