# Phase B Spec — Adjudication Experiments (PRE-REGISTERED before any data is collected)

**Purpose:** decide, by measurement, which success/score-prediction model for dual-style distinguishers matches practice in the regimes where they disagree — the estimator-input validity map (PROJECT-SPEC.md H2).

## Models under test
- **M1 (MATZOV-style / independence heuristic):** score of a candidate treated as Gaussian with variance derived from independence assumptions over sieve/dual vectors (MATZOV 2022; Guo–Johansson 2021 lineage). This is what the estimator's default `dual_hybrid` path assumes.
- **M2 (Ducas–Pulles corrected model):** score distributions from uniformity-in-ball for sieve outputs, Gaussian integrated over error length for the correct guess (ePrint 2023/1850).
- Prediction source: implement both models' *predictions* from their equations as stated in the papers (cite exactly); where a formula is ambiguous, implement the most standard reading and document the choice BEFORE seeing experiment data.

## Experiment design
- **Attack family available without g6k:** classical dual distinguisher (Albrecht 2017 style) with BKZ-reduced bases from fpylll: sample short vectors from the reduced dual basis, compute distinguisher score S = |Σ e^T v| / normalization, for correct vs. random secret (wrong) guesses.
- **If g6k installs:** extend to sieve-sampled short vectors (the regime the dispute is actually about). Try conda-forge / source build; if it fails on arm64, document the failure and run the fpylll-only grid — the validity map then covers the non-sieve regime, honestly labeled.
- **Grid (pre-registered):** n ∈ {40, 50, 60, 70, 80}; q ≈ α·n regimes matching small-q LWE; secret: binary + centered-binomial (CBD matching Kyber-like); m swept to respect attack sample bounds; 20+ seeds per point (fpylll seeding); error rates α ∈ {0.005, 0.01} scaled per n.
- **Measured quantity per point:** empirical advantage A = |score distribution shift| (e.g., correct-guess z-score distribution over seeds, KS distance between predicted and empirical score CDFs).
- **Decision rule (fixed before data):** for each point, the model whose predicted score CDF is not rejected by a KS test at level 0.01 AND has smaller KS distance is "supported". A regime map is built from the points where M1 is rejected but M2 supported, both rejected, both supported, etc.

## What would falsify H2 (project spec)
If M1 and M2 predictions agree within measurement error at all reachable points → no adjudication at our scale; document and shift H2 scope to larger published-data reuse (D–P released artifacts at higher dims — reuse their data for the map).

## Artifacts
- `dualattacks/` package: basis reduction + sampling + scoring + both prediction models + KS machinery.
- `dualattacks/results/*.json`: one record per (n, α, secret, model, seed): predicted CDF params, empirical stats, KS stat, p-value.
- `dualattacks/VALIDITY.md`: the regime map tables + plots.
- Every run logged with seed, fpylll version, machine profile. No post-hoc grid changes: amendments require a dated note in this file.

## Honesty constraints
- Predictions implemented before experiments run (this file is the timestamp).
- Failed/flat results are reported, not hidden.
- No parameter cherry-picking: the grid above is committed.

---

## Amendment (dated 2026-12-25, agent: Phase B experimental cryptanalysis engineer)

**Sieve-regime extension (user-authorized priority change).** The
pre-registered grid above runs the BKZ-only (non-sieve) dual
distinguisher. A g6k source build was completed on this machine (see
dualattacks/g6k-build.sh and dualattacks/g6k-patches/; the build passes
the upstream sieve smoke test on arm64). We extend the pre-registered
design with a sieve-regime grid:

- dims n in {40, 50, 60, 70}; same q = 3329, alpha in {0.005, 0.01},
  both secrets (binary, CBD eta=2), kernel lattice of rank m = 4n,
  BKZ-20 reduced;
- dual vectors = the full output db of a g6k bgj1 sieve on the first
  56 coordinates of the reduced kernel basis (dimension-for-free
  projection; db vectors are lifted basis-coefficient combinations and
  remain exact kernel vectors);
- 10 seeds per point (amended minimum from 20; the machine is shared
  and heavily contended — 12 cores, load from concurrent jobs);
- measurement: empirical score variance over seeds vs (a) the M1
  independence/Gaussian variance prediction and (b) the M2
  Ducas–Pulles corrected variance prediction, per point, plus the KS
  verdicts of both predicted score CDFs against the empirical score
  distribution (same decision rule as above);
- everything else (decision rule, honesty constraints, artifacts)
  unchanged.

**Second amendment note (same date).** For the non-sieve grid at
n = 80: 15/20 seeds complete; 5 seeds per point abort irrecoverably
inside fplll's BKZ ("infinite loop in babai", including the dpe and
bounded-tour fallback paths). These are logged as failures in
results/grid_n80_*.json, not imputed. The n=80 points are therefore
reported with 15 seeds; all other points have 20/20.

## DATED AMENDMENT 3 (2026-12-25, post-adversarial-review — integrity note)
1. DEVIATION DISCLOSURE: the implemented "M2" (per-vector exact-second-moment variance) is WEAKER than the model pre-registered above ("uniformity-in-ball / Ducas–Pulles corrected"). The pre-registered joint/correlation model was NOT implemented in the original grid. The original "both models falsified" wording is therefore retracted; the supported statement is "per-vector predictions (M1 and per-vector-M2) underpredict sieve-regime score variance at the strong-signal point."
2. The binary-vs-CBD axis is a NO-OP by construction: the distinguisher score depends only on (db, e), not on the secret distribution. All 8 cbd sieve points reinterpreted as replicate seeds of the same experiment (they agree only within large noise: 33x vs 5.4x), demonstrating 10-seed variance, not a conditioned result.
3. Headline statistic corrected: the 33x variance ratio is driven by 2 of 10 seeds (jackknife: 16.9x dropping the largest, ~3.9x dropping two). Robust central estimate ~4x. Heavy-tailed; chi-square CIs are inapplicable (circular). Reporting will use leave-one-out distributions + within-db designs.
4. Prior art acknowledged: Bashir & Wiemer (ePrint 2023/1238, J. Math. Cryptol. 2025) demonstrate the covariance effect theoretically and experimentally; Li & Zheng (2026/1048) give closed-form covariance predictions. The sieve-regime result of this project is an independent small-scale replication, NOT a novel discovery.
5. Repositioned contribution: the estimator-level audit (sensitivity map on defensible model sets, defects, methodology, quantified trust statement) is the primary contribution; sieve experiments serve as validation of measurement machinery and independent replication.

---

## DATED AMENDMENT 4 (2026-12-25, post-adversarial-review — design additions, pre-registered before data collection)

Responding to referee findings F1-F8, the following experiments and model
implementations were specified BEFORE their data was collected (the
within-db/repetition results below were produced after this note):

1. REAL JOINT MODELS (F1). `predictions.py` extended with:
   - M3 "DP-joint": the fixed-db exact pairwise variance decomposition
     Var(S) = ΣVar_i + Σ_{i≠j}Cov_ij with Cov_ij = (μ(v_i+v_j)+μ(v_i−v_j))/2
     − μ(v_i)μ(v_j); μ exact for the rounded-Gaussian error via per-coordinate
     characteristic tables; pair terms under the continuous-Gaussian reading
     μ(v)=exp(−2π²σ²‖v‖²/q²), validated per-db against the exact expression
     (max log-deviation reported per db). This is the fixed-db reading of
     Ducas–Pulles 2023/1850 (Heuristics 2-3) + the cross-term structure of
     2023/302; the LITERAL i.i.d.-db reading of their V_S(rp) (which equals
     the per-vector sum) is also retained and labeled.
   - M4 "LZ": Li–Zheng 2026/1048 Theorem 1 closed form, both readings of ℓ
     (mean norm / RMS norm), σ_θ² = 1/β_sieve per their Assumption 4.
   - Validation against Monte-Carlo BEFORE use: M3 213.53 / M4 212.42 vs
     MC 213.60 ± 0.48 (synthetic db, 4×10⁵ fresh errors).
2. WITHIN-DB DESIGN (F2). Fix the sieve db; score T=200 fresh LWE instances
   (fresh (s,e)); 5 independent dbs per point; 2000 H0 uniform-target scores
   per db. Points: strong (n=40, α=0.005, binary) and weak (n=40, α=0.01,
   binary). Decomposition: E_db[Var(S|db)] + Var_db(E[S|db]).
3. REPETITION REGIME (F5). Fixed db; R=1000 repetitions; repetition r uses a
   random subset of m ∈ {128,512,2048,N} vectors and a fresh instance;
   competitors T_cand ∈ {1,16,256} uniform-target scores of the same subset
   (resampled from a pool of 4000; documented approximation). Success
   condition = the estimator's own structure (Gaussian score vs max of
   Gaussian competitors); variance inputs M1/M3/M4; amplification 1−(1−p)^k.
4. STATISTICS (F3). Leave-one-out and leave-two-out jackknife distributions
   of the variance ratio; exact KS (scipy method='exact', simple hypothesis:
   parameters predicted per seed, not fitted); χ² CIs dropped (circular);
   power analysis for n = 10-50 seeds under Gaussian and t₅ sampling.
5. F4: all cbd points are replicate seeds (the score depends only on (db,e));
   never presented as conditioned results.
6. F6: extension grid (run_sieve_ext.sh) re-run to completion: 180 jobs,
   seeds 1100-1119/1114, n=40 α∈{0.0025,0.005,0.0075} + n=45/50 α=0.005.
   Final robust statistics over the full pool (350 sieve runs, 0 failures).
7. F7/F8: defensible-model set fixed BEFORE recomputation:
   red_cost_model ∈ {MATZOV, BDGL16, GJ21, Kyber} + all nn sub-model cells;
   exclusions (CheNgu12, LaaMosPol14, ABFKSW20, ABLR21, ChaLoy21, ADPS16×2,
   mitm analytical/numerical) with reasons recorded in
   dualattacks/analyze_defensible.py. Kyber-512 verdict computed at the
   estimator's own recorded operating points (dualattacks/analyze_kyber_verdict.py).
8. Anomaly protocol: any point whose full-pool jackknife range excludes the
   predicted ratio in EITHER direction gets a dedicated within-db follow-up
   before any claim is made (triggered by the sub-1 ratios at α=0.0075 and
   n=45/50, α=0.005).
