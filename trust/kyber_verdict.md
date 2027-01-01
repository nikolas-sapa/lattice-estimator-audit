# Kyber-512 — Completed Quantified Verdict (F8)

**Status: FINAL** (2026-12-25). Every number below is computed from
(a) the append-only audit log `trust/results/run_log.jsonl` (estimator @
6876cd014402e136663b93143283fae37c455ff7, vendored unmodified), and
(b) the corrected sieve-score covariance models implemented in
`dualattacks/predictions.py` and validated experimentally
(`dualattacks/VALIDITY.md` §4; computation:
`dualattacks/analyze_defensible.py`, `dualattacks/analyze_kyber_verdict.py`;
machine-readable outputs: `dualattacks/results/defensible_sensitivity.json`,
`dualattacks/results/kyber_verdict_numbers.json`).

Parameter set: ML-KEM-512 / Kyber round-3 (`estimator/schemes.py`):
n = 512, q = 3329, m = 512, Xs = Xe = CenteredBinomial(3)
(σ = √(3/2) ≈ 1.2247). NIST Category-1 threshold: 2^143 gate ops
(the estimator's convention; quantum-cost models aside — see §5).

---

## 1. The defensible model set (F7)

Per the adversarial-review guidance, the interval below is computed ONLY
over the cost models actually cited in PQC security claims:

- **red_cost_model ∈ {MATZOV, BDGL16, GJ21, Kyber}** — the estimator
  default and NIST-process model (MATZOV), the classical sieving model
  used as the Kyber team's verification baseline (BDGL16), the
  Guo–Johansson dual-attack line (GJ21), and the Kyber submission's own
  model (Kyber).
- **nn_search_cost**: every sub-model of the Kyber/GJ21/MATZOV classes
  (7 each); each (base, nn) pair is a legitimate cell of the
  red_cost × nn surface.
- **Excluded**, with reasons: CheNgu12, LaaMosPol14, ABFKSW20, ABLR21,
  ChaLoy21 (legacy / poly-space models not cited in current PQC
  claims); ADPS16 classical+quantum (core-SVP-style counting, superseded;
  reported as a boundary case); `mitm_optimization ∈ {analytical,
  numerical}` on the EJK20 dual-hybrid (crashes: `RuntimeError: β = 47 >
  d = 26` — no numbers exist to include). The 7 Kyber-class nn cells
  crash on `LWE.dual_matzov` (`Kyber.short_vectors() got an unexpected
  keyword argument 'sieve_dim'`) — a logged estimator defect; the
  Kyber-class cells enter only through the full-estimate default-nn run.

Effect of the restriction: the full-knob spread of the best-attack cost
for Kyber-512 is **96.1 bits**; restricted to the defensible set it is
**15.0 bits**. One-at-a-time sweeps are adequate on this surface: the
joint (red_cost × nn) spread is 14.97 bits, bounded by (never exceeding)
the sum of the maximal marginal spreads, 17.19 bits — the two dominant
knobs interact sub-additively on Kyber-512, so one-at-a-time sweeps
nearly bound the joint spread (they OVERSHOOT by ~15%, i.e. the
one-at-a-time interval is conservative, not optimistic).

## 2. The defensible interval (as computed by the estimator's own models)

| quantity | log2 cost |
|---|---|
| **Best attack, defensible set — minimum** | **131.8** (dual_hybrid_matzov, MATZOV(nn='list_decoding-t_count')) |
| Best attack, defensible set — maximum | 146.787 (GJ21 all_pairs-classical cell and RC.Kyber full-estimate, both limited by primal BDD) |
| Best PRIMAL attack (usvp/bdd), defensible set | 140.2 (MATZOV) — 142.6 (BDGL16) — 146.8 (Kyber, GJ21) |
| NIST Cat-1 threshold | 143.0 |

The estimator's own models therefore do not decide Category 1 for
Kyber-512 even before any model criticism: the defensible interval
[2^131.8, 2^146.8] straddles 2^143, and the decisive spread is driven by
the dual-sieve attacks (bottom of the interval) against the cost-model
choice (top).

**Accounting note.** The equal values in `defensible_sensitivity.json`
are minima, not two independent dual estimates. In `dualattacks/analyze_defensible.py`, `best_attack` selects the lowest successful reported cost for each full estimate. For an NN cell the aggregation takes the minimum of the recorded cell and `best_other[base]` (the minimum from the full runs excluding both dual-hybrid labels). The GJ21 all-pairs-classical cell is limited by its GJ21 BDD minimum, while the RC.Kyber full-estimate selects BDD directly; the recorded BDD values across those two distinct base models are exactly equal. RC.Kyber could not cost the dual components (Defect 1), so the upper endpoint cannot be attributed to dual_hybrid. This documents the existing aggregation and recorded outputs only.

## 3. The corrected sieve-model evaluation (the new result)

Every dual-sieve configuration in the defensible set bases its success
condition on the Independence Heuristic (the estimator's
`lwe_dual.py` states this in source: "Here, assume the Independence
Heuristic, cf. [ia.cr/2023/302]"). The corrected models — Ducas–Pulles
(2023/302, 2023/1850) and Li–Zheng (2026/1048, Theorem 1), validated by
our within-db experiments (predicted/measured variance ratio 1.025 at
the strong point; `dualattacks/VALIDITY.md` §4) — predict, at the
estimator's OWN recorded optimal operating points (β, β_sieve, N, m, ζ,
k_fft, p from each cost record):

| config (best 5 of 14) | rop log2 | β_sieve | K (pair excess) | F = variance inflation | z under independence | z corrected | z required |
|---|---|---|---|---|---|---|---|
| MATZOV(nn='list_decoding-t_count') | 131.8 | 398 | 17.6 | 1.7×10⁵ | 97.5 | **0.239** | 12.5 |
| MATZOV(nn='list_decoding-naive_classical') | 134.6 | 392 | 20.1 | 6.8×10⁴ | 58.2 | **0.223** | 12.8 |
| MATZOV(nn='list_decoding-dw') | 134.6 | 397 | 19.3 | 6.5×10⁴ | 58.2 | **0.227** | 12.8 |
| GJ21(nn='list_decoding-t_count') | 136.2 | 396 | 19.5 | 6.6×10⁴ | 58.2 | **0.227** | 12.8 |
| GJ21(nn='list_decoding-dw') | 139.1 | 395 | 8.3 | 2.6×10⁷ | 1771.6 | **0.348** | 12.7 |

Over ALL 14 defensible dual-sieve cells: corrected variance inflation
F = 6.5×10⁴–2.7×10⁷ (16.0–24.7 bits), corrected z = **0.22–0.35**,
required z = 12.5–15.8. The failure is structural, not a matter of
tuning: with cross-vector covariance, the correct-guess signal-to-noise
ratio **saturates at 1/√K as the number of dual vectors grows at fixed
block size** (mean and cross-variance both grow ∝ N²ε²), so no increase
in the number of dual vectors — the only knob the attack has left at
fixed β — can restore the advantage. Every defensible dual-sieve
configuration fails its own success condition under the corrected
models by a factor of ~35–70 in z.

Direction-independence of the conclusion: the corrected-model evaluation
(F as an upper bound — it ignores any dilution of cross terms by the
FFT/modulus-switching noise) and the independent Ducas–Pulles geometric
"contradictory regime" criterion (their Fig. 2 places the GJ21/MATZOV
Kyber-512 instantiations deep inside it; our reproduction: T =
2^112–2^180 candidate scores at β_sieve = 365–398) agree. The H0-side
floor phenomenon (heavier-than-Gaussian tails of the competitors'
scores) would only reduce the success probability further.

## 4. The final statement (for the paper)

> **Kyber-512 (ML-KEM-512), NIST Category 1.** Under the defensible
> model set (the four cost model families actually cited in PQC
> security claims, with all their nearest-neighbour sub-models), the
> lattice-estimator's best-attack cost for Kyber-512 ranges over
> **[2^131.8, 2^146.8]** — a 15.0-bit interval that straddles the
> Cat-1 threshold 2^143; one-at-a-time knob sweeps bound this joint
> spread (14.97 bits ≤ 17.19 bits summed marginals). Every configuration
> below 2^140.2 is a dual-sieve attack whose success condition rests on
> the Independence Heuristic; evaluated at the estimator's own recorded
> operating points with the corrected covariance models of Ducas–Pulles
> and Li–Zheng — which we validate experimentally to within 2.5% at
> small scale — **every one of these configurations fails its success
> condition** (correct-guess z = 0.22–0.35 where ≥ 12.5 is required;
> corrected variance exceeds the independence value by 2^16–2^24.7 (approximately 6.5e4 to 2.7e7) in
> the models' units; the shortfall cannot be closed at fixed block
> size). No re-optimization of the dual-sieve attack under the corrected
> models exists in the estimator, so no dual-sieve cost below the best
> primal attack is certified. **The supportable statement is therefore:**
> the best certified attack on Kyber-512 costs between **2^140.2 and
> 2^146.8** operations under the defensible model set; the claim
> "Kyber-512 meets NIST Category 1" is **not established at the
> point-estimate level** — the certified interval straddles the
> threshold, its lower edge rests on primal-attack cost models and its
> upper edge on the Kyber submission's own model, and any single-number
> claim (e.g. "2^142.2") carries an unquantified model risk of at least
> ±3.3 bits (half the defensible spread) on the primal side alone.

## 5. Caveats, stated plainly

1. **The certified floor 2^140.2 is itself model-dependent** (primal
   attacks under MATZOV's cost model; under BDGL16 it is 2^142.6, under
   Kyber/GJ21 2^146.8). Primal-attack success conditions were not part
   of this audit's adjudication (no dual-style score statistics); the
   interval is a statement about the estimator's model space, not about
   the true hardness of Kyber-512.
2. **The dual-sieve failure verdict is a model extrapolation**: the
   corrected covariance models are validated here at β_sieve = 56
   (and by Li–Zheng at β_sieve ≥ 80); the Kyber-512 evaluation applies
   them at β_sieve ≈ 365-398, where their internal assumptions hold and
   where the independent Ducas–Pulles contradiction applies, but no
   direct experiment at that scale exists (out of reach by ~15 orders
   of magnitude in computation). The verdict is "not certified", not
   "certified broken".
3. **No re-optimized dual-sieve attack was computed.** The corrected
   models show the as-tuned configurations fail; whether a differently
   configured dual-sieve attack could beat 2^140.2 is exactly the open
   question the corrected models raise (Ducas–Pulles suspend judgment;
   Li–Zheng provide the tool but the estimator cannot express it). This
   is the concrete next step for anyone wishing to restore the dual
   route at Kyber-512.
4. **Quantum cost models are out of scope** of the defensible set as
   defined (the four families above are the classical-cost models cited
   for the Cat-1 claim; ADPS16-quantum appears only as a boundary case
   in the appendix data).
5. All claims trace to: `trust/results/run_log.jsonl` (audit runs),
   `dualattacks/results/within_db_*.json` (validation),
   `dualattacks/results/kyber_verdict_numbers.json` (per-cell
   evaluation), scripts named above. No number is hand-entered.
