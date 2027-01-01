# VALIDITY — Phase B adjudication of dual-attack score predictions

**Status: FINAL for this project phase** (revised 2026-12-25 after
adversarial review; supersedes the interim versions of the same date).
Machine: Apple M3 (12 cores), Python 3.15.3, fpylll 0.6.4 / fplll 5.5.0,
g6k (arm64 source build per `g6k-build.sh`). Every number below is
computed from the per-run JSON records in `results/` — none interpolated;
failed seeds logged, never imputed (the full sieve grid completed 350/350
runs with zero failures). Scripts: `analyze_robust.py` (robust
statistics), `run_within_db.py` (within-db design), `run_repetition.py`
(repetition regime), `analyze_defensible.py` / `analyze_kyber_verdict.py`
(estimator-level consequence).

---

## 1. What was asked, and what changed after review

The pre-registered question (PHASE-B-SPEC.md): does the estimator's
score-prediction model for dual distinguishers match practice, and where
does it fail?

The adversarial review established that our originally implemented "M2"
(per-vector exact second moments) was a **strawman**: neither the
Ducas–Pulles model (ePrint 2023/302, 2023/1850) nor the Li–Zheng
closed-form model (ePrint 2026/1048) predicts score variance without
**cross-vector covariance terms**. This revision implements the real
models (§3), adds a within-db variance design (§4), robust statistics
with exact KS and power analysis (§5), the repetition-regime experiment
(§6), and the estimator-level consequence at the Kyber-512 operating
points (§7). It also documents a **new methodological finding about our
own grid** discovered by the anomaly protocol (§5.2): same-seed
binary/cbd runs share the sieve database *and* most of their error
draws, so the original grid's "binary vs CBD" axis was worse than a
no-op — its runs are partially duplicated samples.

**Headline (corrected, and boring in the right way).** At the
strong-signal point (n=40, α=0.005, binary), the independence-based
variance (M1, var = N/2) underpredicts the within-db score variance by
a factor **10.8** (5 sieve databases × 200 fresh LWE instances each;
jackknife-robust; the grid-pooled binary-only 35-seed ratio is 18.5
[13.3, 19.1] — the same quantity, unbiased but upward-skewed in a small
heavy-tailed sample). The
real covariance-aware models — the exact fixed-db pairwise model in the
Ducas–Pulles structure and the Li–Zheng closed form — predict that
variance to within **2.5%** in aggregate (worst single db: 14%); across
all five tested points the measured/predicted ratio is 0.94–1.08. The
cross-vector covariance terms carry 89–91% of the variance. **The
"unexplained excess" of the interim report is the published covariance
effect, confirmed and quantified — not a new discovery.** Its
estimator-level consequence is nevertheless sharp: at the estimator's
own Kyber-512 dual-sieve operating points, the independence-based
success condition has a predicted required-z / corrected-z shortfall
ratio of 36.6–58.6 across the 14 recorded cells in
`kyber_verdict_numbers.json` (35.9–70.8 is the conservative cross-cell
envelope obtained from separate extrema, not the paired ratio range).
Under that model extrapolation no defensible dual-sieve configuration
survives the corrected models, and the certified interval for Kyber-512,
[2^140.2, 2^146.8], still straddles the NIST Cat-1 threshold (§7).

## 2. Experimental design (pre-registered + dated amendments)

- LWE instances b = A·s + e (mod q), q = 3329, m = 4n samples,
  e = round(σ·Z), σ = α·q; secrets binary / CBD η=2 (see §5.2 for what
  the CBD runs actually are).
- Dual vectors: exact kernel-lattice basis, BKZ-20 reduced (fpylll);
  sieve-regime vectors = full output db of a g6k bgj1 sieve on the first
  56 coordinates of the reduced kernel basis (dimension-for-free
  projection), lifted to exact kernel vectors; db ≈ 10,080 vectors.
- Score S = Σ_i cos(2π⟨v_i, b⟩/q) = Σ_i cos(2π⟨v_i, e⟩/q) — the kernel
  identity ⟨v, As⟩ ≡ 0 (mod q) is exact and was re-verified
  computationally (score computed via b and via e agree to the last
  digit).
- Grid: n ∈ {40,45,50,60,70}, α ∈ {0.0025,0.005,0.0075,0.01}; seeds
  1000-1009 (original) + 1100-1119 (extension) + 2000-2005, 3000-3005
  (db-building/anomaly runs, reused as grid seeds).

## 3. The models (implemented in `predictions.py`)

For a FIXED dual-vector set W = {v_1..v_N} and e drawn from the error
distribution, S = Σ_i cos(2π⟨v_i,e⟩/q) has the EXACT variance
decomposition over e:

    Var(S) = Σ_i Var_i + Σ_{i≠j} Cov_ij,
    Var_i  = 1/2 + μ(2v_i)/2 − μ(v_i)²,
    Cov_ij = (μ(v_i+v_j) + μ(v_i−v_j))/2 − μ(v_i)μ(v_j),

with μ(v) = E[cos(2π⟨v,e⟩/q)] (product-to-sum identity). This is the
common structure of:

- **M3 "DP-joint"** — the fixed-db reading of Ducas–Pulles: ePrint
  2023/1850 §3 (Heuristics 2–3, Corollary 1) models the db as
  i.i.d.-uniform-in-ball and transfers the resulting variance to the
  target distribution; ePrint 2023/302 §4 + App. A identify the cross
  terms as the failure mode of the Independence Heuristic. BOTH readings
  implemented: (a) *literal i.i.d.-db* — variance over the db
  randomness, which for i.i.d. db vectors equals the per-vector sum
  (no cross terms; numerically ≈ the old M2), and (b) *joint fixed-db* —
  the variance over fresh targets for the FIXED db, containing the
  pairwise cross terms. Reading (b) is the experimentally testable,
  attack-relevant one (a fixed sieve db scoring many targets).
- **M4 "LZ"** — Li–Zheng (2026/1048), Lemma 6 + Theorem 1: closed form
  with ρ(t) = exp(−2π²σ²t²/q²), per-vector variance
  ½ − ρ(‖w‖)²/2 + ρ(‖w‖)⁴/2, and pairwise covariance summed under their
  Assumption 4 (cos of the angle between distinct sieve vectors ~
  N(0, 1/β_sieve)):
  V[F_W] ≈ Σ_w[½ − ρ(‖w‖)²/2 + ρ(‖w‖)⁴/2]
           + |W|(|W|−1)·ρ(ℓ)²·(exp(2Δ²ℓ⁴/β_sieve) − 1).
  Their ℓ ("expected vector length") is ambiguous between the mean norm
  and the RMS norm; BOTH implemented (`ell_mode="mean"/"rms"`); they
  differ by <0.3% in all our instances.

Numerics: μ(v) is exact for the rounded-Gaussian error via a
per-coordinate characteristic table (μ(v) = Re Π_j φ(v_j mod q / q)).
Pair terms do not factor per coordinate; they use the
continuous-Gaussian reading μ(v) ≈ exp(−c‖v‖²), c = 2π²σ²/q², validated
on every db against the exact expression on 2×10⁵ random pairs: max
log-deviation 0.0035 (≈0.35%). The O(N²) sum runs in blocks over the
Gram matrix (10⁸ ordered pairs in seconds).

**Validation against Monte-Carlo before use** (synthetic 400×24 db,
4×10⁵ fresh errors): M3 predicts 213.53, M4 predicts 212.42, simulation
gives 213.60 ± 0.48.

## 4. Within-db variance decomposition (F2) — `run_within_db.py`;
`results/within_db_strong.json`, `within_db_weak.json`,
`within_db_n45_a0.005.json`, `within_db_n40_a0.0075_6dbs.json`,
`within_db_n50_a0.01.json`

Design: fix the sieve db; score T = 200 fresh LWE instances (fresh
(s,e), independent RNG streams); repeat over independent dbs; 2,000
H0 uniform-target scores per db. This measures Var(S | db) directly,
separated from between-db variation — impossible in the original design
where every sample changed both db and e.

| point (n, α) | dbs | E[Var(S\|db)] | per-db range | M1 pred. | ratio vs M1 | M3 pred. (per-db) | measured/M3 |
|---|---|---|---|---|---|---|---|
| 40, 0.005 (strong) | 5 | 54,507 | 40,177–64,507 | 5,040 | **10.81** | 53,155 (46.9k–57.9k) | **1.025** (0.86–1.11) |
| 40, 0.010 (weak) | 5 | 5,418 | 4,616–6,091 | 5,040 | 1.075 ± 0.10 | 5,040 (no cross terms) | 1.075 |
| 45, 0.005 | 3 | 6,152 | 5,942–6,381 | 5,040 | 1.221 | 6,148 (6.09k–6.24k) | **1.001** |
| 40, 0.0075 | 6 | 5,492 | 4,905–6,033 | 5,040 | 1.09 | 5,145 (5.13k–5.16k) | 1.067 |
| 50, 0.010 | 3 | 4,763 | 4,411–5,163 | 5,040 | 0.945 ± 0.05 | 5,040 | 0.945 |

Additional findings at the strong point: Var_db(mean within db) = 490
(0.9% of total) — the variance is a property of the score, not mainly
of the db, and per-db predictions are meaningful; the cross terms carry
**89–91%** of the total variance; the Li–Zheng closed form tracks even
the db-to-db variation (least-predictable db is least-predicted); H0
(uniform targets) variance = 4,825–5,046 vs predicted 5,040 — **no
excess**, because the cross terms vanish for uniform targets
(orthogonality of distinct characters; the db contains no ±pairs mod
q). The inflation is a correct-guess-side phenomenon.

**Verdict (F1/F2): the real models absorb the excess — completely.**
At every tested point the measured within-db variance matches the exact
pairwise / Li–Zheng prediction within 0.1–7.5% (all within sampling
error), while M1 misses by up to 10.8×. The crossover between the
"safe" and "unsafe" regimes is where the theory says it is (the
Gaussian window c = 2π²α² tightens as α grows, killing the cross
terms: at α=0.01 the predicted excess is 0.001% and the measured one is
7.5% ± 10%).

## 5. Robust statistics over the full seed pool (F3, F4, F6) —
`analyze_robust.py`, `results/robust_stats.json`

### 5.1 Final per-point table (clean instruments)

Because of the duplication finding (§5.2), the primary table uses, per
(n, α), only the INDEPENDENT draws: the binary-series seeds (each a
distinct independent stream). CBD draws are excluded from variance
claims (they partially duplicate same-seed binary draws); they are
retained in the JSON as paired replicates.

| n  | α     | mode | seeds | ratio | LOO median [min,max] | LTO med | exact KS p |
|----|-------|------|-------|-------|----------------------|---------|------------|
| 40 | 0.0025| bin  | 20    | 127.29 | 130.28 [94.25, 134.36] | 133.68 | 0.0000 ** |
| 40 | 0.005 | bin  | 35    | 18.49  | 18.78 [13.26, 19.05]  | 19.00  | 0.0008 ** |
| 40 | 0.0075| bin  | 26    | 0.97   | 0.99 [0.84, 1.01]     | 1.00   | 0.030 |
| 40 | 0.01  | bin  | 15    | 1.10   | 1.15 [0.79, 1.19]     | 1.16   | 0.33 |
| 45 | 0.005 | pool | 33    | 0.97   | 0.99 [0.73, 1.00]     | 1.00   | 0.12 |
| 50 | 0.005 | pool | 50    | 1.01   | 1.02 [0.84, 1.03]     | 1.03   | 0.79 |
| 50 | 0.01  | pool | 23    | 0.93   | 0.96 [0.81, 0.98]     | 0.95   | 0.92 |
| 60 | 0.005 | pool | 20    | 1.67   | 1.74 [1.35, 1.76]     | 1.72   | 0.49 |
| 60 | 0.01  | pool | 20    | 0.98   | 0.99 [0.86, 1.03]     | 0.99   | 0.34 |
| 70 | 0.005 | pool | 20    | 1.25   | 1.29 [0.96, 1.32]     | 1.27   | 0.89 |
| 70 | 0.01  | pool | 20    | 0.74   | 0.77 [0.54, 0.78]     | 0.79   | 0.41 |

(\*\* = rejected at the pre-registered 0.01 level. "bin" = binary-series
only (independent draws); "pool" = both dists pooled — their paired
score correlation is ≈0 at n ≥ 45 (§5.2), so those draws are effectively
independent, while at n = 40 it is 0.33-0.47 and the binary-only series
is used. Generated by `analyze_robust.py` ("pooled view"); per-dist
views and full jackknife distributions in `results/robust_stats.json`.
Generated output replaces any hand-typed table.)

Reading of the table: at α ≤ 0.005, n = 40 the M1 ratio is 18.5-127
with jackknife ranges far from 1, and the exact KS test rejects the
predicted Gaussian CDF (p ≤ 0.0008) — **M1 is falsified as a variance
model there, decisively and robustly**. Everywhere else the ratios sit
in 0.93-1.67 with no KS rejection at the 0.01 level — consistent with
the models, noting (i) the mild elevations at (45/60/70, 0.005) are
partly predicted by M3 itself (at (45, 0.005) the model predicts 1.22
and the within-db measurement gives 1.221), and (ii) the mild deficits
at (50/70, 0.01) are within the duplication-complicated sampling noise
at 20 draws (the within-db instrument at (50, 0.01) measures
0.945 ± 0.05). The within-db design (§4) is the better estimator of the
actual variance at the strong point (10.8×): the grid-pooled 18.5 is
the same quantity estimated from 35 heavy-tailed samples (unbiased but
extremely skewed).

**Power analysis** (two-sided level-0.05 variance-ratio test; Gaussian
sampling / heavy-tailed t₅):

| seeds | r=1.5 | r=2 | r=3 | r=5 | r=10 |
|---|---|---|---|---|---|
| 10 | 0.18/0.20 | 0.39/0.34 | 0.71/0.59 | 0.92/0.85 | 0.99/0.98 |
| 20 | 0.29/0.29 | 0.63/0.52 | 0.93/0.83 | 1.00/0.98 | 1.00 |
| 50 | 0.56/0.47 | 0.93/0.82 | 1.00 | 1.00 | 1.00 |

At 10-25 seeds, a true 1.5-2× deviation is usually undetectable: the
0.6-1.2× entries above are not interpreted, and this table is part of
the deliverable precisely to prevent over-reading them.

### 5.2 Finding: the binary/CBD "axis" shared its randomness (F4, refined)

Amendment 3 already noted the axis is a no-op by construction (the score
depends only on (db, e)). The anomaly protocol (Amendment 4, item 8),
triggered by sub-1 pooled ratios, found it is WORSE than a no-op:

- At the same seed, the binary and cbd instances share A (it is the
  first draw of the shared RNG stream) — hence, deterministically, the
  SAME sieve database (verified: predicted means identical to machine
  precision at every paired point).
- Their errors are NOT independent: at n=40 the two error vectors share
  **102 of 160 identical underlying normal draws** (sorted-value
  correlation 0.998) — an overlap of the numpy PCG64 stream segments
  consumed by `gen_instance` (the cbd secret draws only slightly more
  of the stream before e is drawn).
- Consequently the paired scores correlate 0.33-0.47 at every n=40
  point (vs ~0 at n ≥ 45, where the secret's stream consumption
  differs more), and the pooled per-point variance estimates mix
  partially duplicated draws: unbiased, but with far larger sampling
  variance than the nominal χ²/jackknife assume.

This dissolves the anomalies that triggered the investigation: the
original "33× (binary) vs 5.4× (cbd)" contrast was two heavily
correlated subsamples of one heavy-tailed distribution; the sub-1
pooled ratios ((40, 0.0075): 0.76; (50, 0.01): 0.61; (70, 0.01): 0.74)
are fluctuations of over-precise nominal error bars, not model
failures — the dedicated within-db experiments at (40, 0.0075) and
(50, 0.01) measured 1.09 and 0.945 ± 0.05 respectively. It also explains
why the original Amendment-3 jackknife on 10 seeds was unstable.

Consequences for this study: (i) all variance claims are restated on
the clean instruments (within-db design; distinct-seed series) — the
headlines above are unaffected; (ii) `reduction.py` gained
`gen_instance_independent` (three independent RNG streams) and a
warning, so future runs cannot reproduce the defect; (iii) the cbd
runs are retained in `results/` as paired replicates, clearly labelled.

## 6. Repetition regime (F5) — `run_repetition.py`;
`results/repetition_strong.json`, `repetition_weak.json` (model columns
recomputed post-hoc with the corrected competitor variance by
`fix_repetition_models.py` — the H0 side has no cross terms (§4), so
competitors keep variance m/2; `p_hat` and all stored predictions
unchanged; the correction note is inside the JSONs)

Design: the estimator-relevant regime is NOT the strong point's z≈4
per-score advantage; it is many small-advantage projections combined by
repetition. Fixing each db, R = 1000 repetitions; repetition r uses a
random subset of m ∈ {128, 512, 2048, N=10080} db vectors and a FRESH
LWE instance; its competitors are T_cand ∈ {1, 16, 256} scores of the
same subset on uniform targets (resampled per repetition from a pool of
4000 — documented approximation). Measured: per-shot success
p̂ = Pr[correct score > max competitor]. Model predictions: the
estimator's own success-condition structure (Gaussian score vs max of
Gaussian competitors — Lemma 6 of 2023/302, the estimator's `fft_solver`
analysis) with three variance inputs: M1 (independence, m/2), M3 (joint),
M4 (Li–Zheng). Medians over 5 dbs:

### Strong point (n=40, α=0.005) — p̂ / p_M1 / p_M3

| m | T_cand=1 | T_cand=16 | T_cand=256 |
|---|---|---|---|
| 128   | 0.625 / 0.631 / 0.627 | 0.133 / 0.127 / 0.138 | 0.019 / 0.013 / 0.018 |
| 512   | 0.732 / 0.747 / 0.725 | 0.274 / 0.236 / 0.271 | 0.075 / 0.039 / 0.070 |
| 2048  | 0.833 / 0.909 / 0.828 | 0.498 / 0.546 / 0.529 | 0.264 / 0.189 / 0.298 |
| 10080 | 0.939 / 0.998 / 0.890 | 0.779 / 0.982 / 0.768 | 0.609 / 0.896 / 0.661 |

(p_M4 agrees with p_M3 to <0.3% everywhere. Weak point (40, 0.01):
p̂ = p_M1 = p_M3 at every cell — e.g. 0.062/0.059/0.059 at T_cand=16 for
every m.)

### Verdict (repetition regime)

1. **The estimator's repetition architecture is validated** — per-shot
   success probabilities and the 1−(1−p)^k amplification match the
   Gaussian success-condition model at every cell of both points,
   PROVIDED the variance input is the corrected, covariance-aware one
   (measured p̂ tracks M3/M4 within ≈0.05 everywhere).
2. **The independence variance — the estimator's actual input —
   overestimates per-shot success** at strong-signal parameters, and the
   distortion grows with the vector budget: parity at m=128, up to
   0.896 predicted vs 0.609 measured at m=N, T_cand=256 (1.5× in p;
   medians: 3 predicted (M1) vs 5 needed (measured) for 99% success;
   per-db 2–3 vs 5–6, from `repetition_strong.json`). The direction is exactly the Ducas–Pulles
   critique: the independence heuristic flatters the attack.
3. **No failure appears in the genuinely small-advantage regime at our
   scale** (m=128: per-shot z ≈ 0.34, all models agree and match). The
   failure region of the default model is set by BOTH the signal
   strength (the cross-term excess grows ∝ m² with the vector budget)
   and the candidate-count regime (§7: at Kyber-512-scale T the
   corrected model kills the attack outright; repetitions cannot help
   because each repetition redraws the same losing game).
4. Residual deviation, stated honestly: at the full-db, T_cand=1 cell,
   p̂ = 0.939 exceeds the corrected prediction 0.890 by ≈0.05 (the
   empirical H1 distribution is slightly right-skewed relative to the
   Gaussian with the correct variance) — opposite in sign to the
   estimator's optimism, and a reminder that the Gaussian SHAPE itself
   is approximate even when the variance is right.

## 7. Estimator-level consequence at the Kyber-512 operating points (F7/F8)

Full detail in `trust/kyber_verdict.md`; computation
`analyze_kyber_verdict.py` from the logged audit runs + the validated
models (`results/kyber_verdict_numbers.json`):

- **Defensible model set** (fixed before recomputation):
  red_cost_model ∈ {MATZOV, BDGL16, GJ21, Kyber} — the models actually
  cited for PQC claims — plus all their nearest-neighbour sub-model
  cells; excluded with reasons: CheNgu12, LaaMosPol14, ABFKSW20, ABLR21,
  ChaLoy21, ADPS16 (legacy), and the broken mitm analytical/numerical
  path. Effect: Kyber-512's full-knob spread of 96.1 bits collapses to
  **15.0 bits** ([2^131.8, 2^146.8]); across all 12 audited schemes the
  defensible spreads are 0-35 bits.
- **Interaction (F7):** over the joint red_cost × nn surface (14 valid
  cells; the 7 Kyber-class cells crash — a logged estimator defect), the
  joint spread of the best-attack cost is 14.97 bits, bounded above by
  the sum of the maximal marginal spreads (17.19): the two dominant
  knobs interact sub-additively, so one-at-a-time sweeps nearly bound
  the joint spread (conservatively).
- **Corrected models at the recorded operating points:** for every
  defensible dual-sieve configuration the estimator's optimizer selected
  (14 cells, β_sieve 365-398, N up to 2^82, T = 2^112-2^180 candidate
  scores), the Li–Zheng corrected variance exceeds the independence
  variance by **6.5×10⁴-2.7×10⁷** and the correct-guess z-score drops
  from the independence claim of 58-1772 to **0.22-0.35**, against a
  required z of 12.5-15.8. The failure is structural: with cross terms
  the signal-to-noise ratio **saturates at 1/√K as the number of dual
  vectors grows at fixed block size** (mean and cross-variance both grow
  ∝ N²ε²) — adding more dual vectors cannot restore the advantage, and
  neither can repetitions (§6.3). The same evaluation at Kyber-768/1024
  gives z_corrected = 0.07-0.19 vs required 15-23.
- **Consistency checks:** the evaluation uses the estimator's own
  recorded N (reproduced exactly from its `Nf` at the recorded
  configuration); F_LZ as computed ignores any dilution of cross terms
  by FFT/modulus-switching noise (an upper bound on the inflation —
  conservative in the attack's favour); the H0-side floor phenomenon
  would only reduce the success probability further; and the
  Ducas–Pulles geometric "contradictory regime" criterion independently
  places the GJ21/MATZOV Kyber-512 instantiations deep inside the
  failure region.

## 8. Final regime map

| regime | M1 (independence) variance | success-probability model | status |
|---|---|---|---|
| Non-sieve (BKZ-basis) dual, n ≤ 80 | correct (ratios 0.85-1.2) | n/a | estimator defaults safe |
| Sieve, weak signal (α ≥ 0.0075, or n ≥ 45 @ α=0.005) | correct within power (0.95-1.22; M3 predicts the small excesses) | validated with corrected variance (and M1 ≈ M3 there) | estimator defaults safe at our scale |
| Sieve, strong signal (n=40, α ≤ 0.005) | **10.8× underprediction** (within-db; 18.5 [13.3,19.1] grid-pooled; ~127× at α=0.0025) | validated with corrected variance; M1 overestimates per-shot success up to 1.5× | M1/M2 falsified; M3/M4 confirmed to 0.1-7.5% |
| Kyber-512 dual-sieve operating points (β_sieve 365-398, T ≤ 2^180) | variance understated by 2^16–2^24.7 (approximately 6.5e4–2.7e7) | **fails: z 0.22-0.35 vs required 12.5-15.8; SNR saturates at 1/√K** | no defensible dual-sieve configuration certified; primal-only floor 2^140.2; interval [2^140.2, 2^146.8] straddles Cat-1 |

## 9. Honest negatives, limitations, prior art

1. Scale: all direct sieve-regime experiments at n ≤ 70 (sieve dim ≤ 56);
   Kyber-scale statements are model extrapolations (β_sieve ×7), flagged as
   such. Li–Zheng's heuristic applicability threshold is 36, whereas
   their own experiments use dimensions ≥ 80 (Section 3.1, p. 12); the
   measured regime is not a direct validation at the production scale.
   The direction is corroborated independently (§7).
2. The non-sieve regime cannot separate M1 from M2/M3 (variance formulas
   agree to ~0.1% at BKZ-20 vector norms): no adjudication there —
   null result, retained.
3. Statistical power at 10-25 seeds is limited to ≥ 2-3× effects
   (§5.1); several mild deviations are explicitly not interpreted.
4. The Gaussian SHAPE of the H1 score is approximate even with the
   correct variance (slight right skew, §6.4); the H0 side matches
   N/2 at our targets but the D-P "floor" phenomenon at scale is not
   directly tested here.
5. Single machine, single q (3329), m = 4n; the q-dependence of the
   crossover is unexplored. The α=0.0025 point's extreme ratio (~127×)
   is measured at one (n, α) only.
6. Prior art: Bashir & Wiemer (2023/1238) demonstrated the covariance
   effect; Ducas–Pulles (2023/302, 2023/1850) the corrected models and
   the contradictory regime; Li–Zheng (2026/1048) the closed-form
   covariance prediction used in §7. This project's contribution is the
   within-db validation design, the robust re-analysis, the
   repetition-regime test, and the estimator-level quantified audit —
   an independent replication and an application, not a new mathematical
   discovery.

## Run-log transparency (2027-01-01)

The Kyber-512 sweep ran twice on 2026-12-24: a failed first pass (15:07–15:15, including 35 TypeErrors) and a clean superseding pass (15:27–15:38), which is the published 60 runs / 9 errors. The combined log contains 120 Kyber-512 rows and 44 errors; the overall 668-row count includes both passes. All other schemes ran once. Both passes remain preserved in the original log. The revised manuscript discloses this accounting in Section 4.2. No results were changed.
