# SENSITIVITY.md — Phase A full-knob sensitivity map (H1)

Harness version 0.1.0. Every cell below is computed from the logged runs in `trust/results/sensitivity_<scheme>.json`, each of which is mirrored entry-by-entry in the append-only `trust/results/run_log.jsonl`. No number in this document is hand-entered.

Environment: estimator @ 6876cd014402e136663b93143283fae37c455ff7 (vendored, unmodified); sage-env (conda-forge sage, python 3.11) on an Apple-silicon Mac. Environment fix applied before any run: sage-env mpmath downgraded 1.4.1 → 1.3.0 to repair sage's erf/mpmath conversion (TypeError: Cannot convert gmpy2.mpz to Integer) — an environment bug, not an estimator bug; without it the SIS infinity-norm path crashes.

## Kyber512

- Family: `LWE`; provenance: estimator/schemes.py (Kyber round-3 spec, Table 1)
- Profile: `fast`; runs: 60 (errors: 9); wall time 758.3 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 19 | 104.3 | 143.8 | 280.8 | 176.45 |
| bdd | 19 | 105.2 | 140.2 | 275.4 | 170.15 |
| bdd_hybrid | 19 | 105.2 | 140.2 | 275.4 | 170.17 |
| bdd_mitm_hybrid | 19 | 247.9 | 262.1 | 311.0 | 63.03 |
| dual | 23 | 109.0 | 149.9 | 295.5 | 186.53 |
| dual_hybrid | 18 | 102.8 | 139.7 | 199.0 | 96.13 |
| dual_hybrid_matzov | 14 | 131.8 | 140.3 | 177.4 | 45.55 |
| dual_hybrid_ejk20 | 12 | 143.8 | 145.5 | 145.5 | 1.74 |
| primal_usvp | 2 | 143.8 | 143.8 | 143.8 | 0.00 |
| **best attack across all knob settings** | 51 | 102.8 | 144.7 | 199.0 | **96.13** |
| **margin to NIST Cat1 (2^143)** | — | -40.2 | — | 56.0 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 102.8, ADPS16-quantum: 106.0, ADPS16-classical: 115.5, LaaMosPol14: 131.6, MATZOV: 139.7, BDGL16: 142.2, GJ21: 145.2, Kyber: 146.8, ABLR21: 174.3, ABFKSW20: 185.2, CheNgu12: 199.0 | 96.13 |
| red_shape_model | LGSA: 140.2, ZGSA: 140.2, GSA: 140.2, CN11: 142.1 | 1.95 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 131.8, MATZOV(nn='list_decoding-naive_classical'): 134.6, MATZOV(nn='list_decoding-dw'): 134.6, GJ21(nn='list_decoding-t_count'): 136.2, GJ21(nn='list_decoding-dw'): 139.1, MATZOV(nn='list_decoding-classical'): 139.7, MATZOV(nn='list_decoding-ge19'): 140.1, GJ21(nn='list_decoding-naive_classical'): 140.6, GJ21(nn='list_decoding-ge19'): 144.7, GJ21(nn='list_decoding-classical'): 145.2, GJ21(nn='random_buckets-classical'): 160.5, MATZOV(nn='random_buckets-classical'): 160.5, MATZOV(nn='all_pairs-classical'): 177.4, GJ21(nn='all_pairs-classical'): 177.4 | 45.55 |
| opt_step | 1: 145.5, 2: 145.5, 4: 145.5, 8: 145.5, 16: 145.5 | 0.00 |
| success_probability | 0.51: 148.5, 0.90: 149.6, 0.99: 149.9, 0.999: 150.0 | 1.57 |
| mitm_optimization | False: 145.5 | 0.00 |
| fft | True: 143.8, False: 145.5 | 1.74 |
| optimize_d | True: 143.8, False: 143.8 | 0.00 |
| conf.max_beta | 1024: 139.7, 1754: 139.7 | 0.00 |
| determinism | repeat#1: 139.7, repeat#2: 139.7 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- nn_search_cost=Kyber(nn='list_decoding-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-dw') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-ge19') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-t_count') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-naive_classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='all_pairs-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='random_buckets-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- mitm_optimization=analytical [LWE.dual_hybrid_ejk20]: RuntimeError: β = 47 > d = 26
- mitm_optimization=numerical [LWE.dual_hybrid_ejk20]: RuntimeError: β = 47 > d = 26

## Kyber768

- Family: `LWE`; provenance: estimator/schemes.py (Kyber round-3 spec, Table 1)
- Profile: `fast`; runs: 60 (errors: 9); wall time 2639.5 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 19 | 160.4 | 204.9 | 485.4 | 324.99 |
| bdd | 19 | 161.2 | 201.0 | 479.2 | 317.93 |
| bdd_hybrid | 19 | 161.2 | 201.0 | 479.2 | 317.94 |
| bdd_mitm_hybrid | 19 | 357.1 | 358.2 | 440.4 | 83.31 |
| dual | 23 | 166.5 | 214.3 | 493.5 | 327.00 |
| dual_hybrid | 18 | 155.7 | 196.4 | 313.3 | 157.56 |
| dual_hybrid_matzov | 14 | 183.4 | 196.7 | 254.1 | 70.72 |
| dual_hybrid_ejk20 | 12 | 203.8 | 206.4 | 206.4 | 2.57 |
| primal_usvp | 2 | 204.9 | 204.9 | 204.9 | 0.00 |
| **best attack across all knob settings** | 51 | 155.7 | 203.8 | 313.3 | **157.56** |
| **margin to NIST Cat3 (2^207)** | — | -51.3 | — | 106.3 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 155.7, ADPS16-quantum: 160.0, ADPS16-classical: 174.3, LaaMosPol14: 186.3, MATZOV: 196.4, BDGL16: 201.5, GJ21: 202.8, Kyber: 208.1, ABLR21: 267.1, ABFKSW20: 289.9, CheNgu12: 313.3 | 157.56 |
| red_shape_model | LGSA: 200.0, ZGSA: 200.0, GSA: 201.0, CN11: 203.9 | 3.92 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 183.4, MATZOV(nn='list_decoding-dw'): 185.9, GJ21(nn='list_decoding-t_count'): 187.8, GJ21(nn='list_decoding-dw'): 190.5, MATZOV(nn='list_decoding-naive_classical'): 190.6, MATZOV(nn='list_decoding-ge19'): 191.5, MATZOV(nn='list_decoding-classical'): 196.4, GJ21(nn='list_decoding-ge19'): 196.9, GJ21(nn='list_decoding-naive_classical'): 197.6, GJ21(nn='list_decoding-classical'): 202.8, GJ21(nn='random_buckets-classical'): 227.4, MATZOV(nn='random_buckets-classical'): 227.4, MATZOV(nn='all_pairs-classical'): 254.1, GJ21(nn='all_pairs-classical'): 254.1 | 70.72 |
| opt_step | 1: 206.4, 2: 206.4, 4: 206.4, 8: 206.4, 16: 206.4 | 0.00 |
| success_probability | 0.51: 212.7, 0.90: 214.0, 0.99: 214.3, 0.999: 214.3 | 1.58 |
| mitm_optimization | False: 206.4 | 0.00 |
| fft | True: 203.8, False: 206.4 | 2.57 |
| optimize_d | True: 204.9, False: 204.9 | 0.00 |
| conf.max_beta | 1024: 196.4, 1754: 196.4 | 0.00 |
| determinism | repeat#1: 196.4, repeat#2: 196.4 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- nn_search_cost=Kyber(nn='list_decoding-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-dw') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-ge19') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-t_count') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-naive_classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='all_pairs-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='random_buckets-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- mitm_optimization=analytical [LWE.dual_hybrid_ejk20]: RuntimeError: β = 47 > d = 26
- mitm_optimization=numerical [LWE.dual_hybrid_ejk20]: RuntimeError: β = 47 > d = 26

## Kyber1024

- Family: `LWE`; provenance: estimator/schemes.py (Kyber round-3 spec, Table 1)
- Profile: `lite`; runs: 36 (errors: 2); wall time 2787.7 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 19 | 224.6 | 275.1 | 745.3 | 520.64 |
| bdd | 19 | 225.5 | 270.7 | 738.3 | 512.83 |
| bdd_hybrid | 19 | 225.5 | 270.7 | 738.3 | 512.84 |
| bdd_mitm_hybrid | 19 | 493.7 | 495.9 | 622.0 | 128.26 |
| dual | 21 | 232.3 | 288.5 | 742.2 | 509.86 |
| dual_hybrid | 18 | 215.4 | 262.0 | 458.8 | 243.40 |
| dual_hybrid_matzov | 4 | 243.1 | 253.7 | 343.4 | 100.36 |
| dual_hybrid_ejk20 | 7 | 273.8 | 277.5 | 277.5 | 3.70 |
| primal_usvp | 2 | 275.1 | 275.1 | 275.1 | 0.00 |
| **best attack across all knob settings** | 34 | 215.4 | 268.6 | 458.8 | **243.40** |
| **margin to NIST Cat5 (2^272)** | — | -56.6 | — | 186.8 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 215.4, ADPS16-quantum: 221.4, ADPS16-classical: 241.8, LaaMosPol14: 248.5, MATZOV: 262.0, GJ21: 268.6, BDGL16: 268.7, Kyber: 278.5, ABLR21: 384.8, ABFKSW20: 417.3, CheNgu12: 458.8 | 243.40 |
| red_shape_model | LGSA: 268.8, ZGSA: 268.8, GSA: 270.7, CN11: 275.4 | 6.62 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 243.1, MATZOV(nn='list_decoding-dw'): 245.5, MATZOV(nn='list_decoding-classical'): 262.0, MATZOV(nn='all_pairs-classical'): 343.4 | 100.36 |
| opt_step | 4: 277.5, 16: 277.5 | 0.00 |
| success_probability | 0.51: 287.0, 0.99: 288.5 | 1.57 |
| mitm_optimization | False: 277.5 | 0.00 |
| fft | True: 273.8, False: 277.5 | 3.70 |
| optimize_d | True: 275.1, False: 275.1 | 0.00 |
| conf.max_beta | 1024: 262.0, 1754: 262.0 | 0.00 |
| determinism | repeat#1: 262.0, repeat#2: 262.0 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- mitm_optimization=analytical [LWE.dual_hybrid_ejk20]: RuntimeError: β = 47 > d = 26
- mitm_optimization=numerical [LWE.dual_hybrid_ejk20]: RuntimeError: β = 47 > d = 26

## ML-DSA-44

- Family: `SIS`; provenance: estimator/schemes.py Dilithium2_MSIS_StrUnf (Dilithium round-3 spec, Table 2 p.15, Eq. (8); ML-DSA = FIPS 204)
- Profile: `fast`; runs: 40 (errors: 0); wall time 334.8 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| lattice | 18 | 107.2 | 149.3 | 311.9 | 204.74 |
| infinity | 21 | 140.2 | 150.6 | 195.9 | 55.70 |
| **best attack across all knob settings** | 39 | 107.2 | 149.3 | 311.9 | **204.74** |
| **margin to NIST Cat1 (2^143)** | — | -35.8 | — | 168.9 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 107.2, ADPS16-quantum: 110.5, ADPS16-classical: 121.8, LaaMosPol14: 140.9, MATZOV: 149.3, BDGL16: 152.2, Kyber: 155.2, GJ21: 155.9, ABLR21: 241.1, ABFKSW20: 272.7, CheNgu12: 311.9 | 204.74 |
| red_shape_model | GSA: 149.3, ZGSA: 149.3, LGSA: 149.3 | 0.00 |
| conf.max_beta | 1024: 149.3, 1754: 149.3 | 0.00 |
| determinism | repeat#1: 149.3, repeat#2: 149.3 | 0.00 |

## ML-DSA-65

- Family: `SIS`; provenance: estimator/schemes.py Dilithium3_MSIS_StrUnf (Dilithium round-3 spec, Table 2 p.15, Eq. (8); ML-DSA = FIPS 204)
- Profile: `fast`; runs: 40 (errors: 1); wall time 609.7 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| lattice | 39 | 155.0 | 201.5 | 500.2 | 345.27 |
| **best attack across all knob settings** | 39 | 155.0 | 201.5 | 500.2 | **345.27** |
| **margin to NIST Cat3 (2^207)** | — | -52.0 | — | 293.2 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 155.0, ADPS16-quantum: 159.8, ADPS16-classical: 176.1, LaaMosPol14: 190.7, MATZOV: 201.5, BDGL16: 206.9, Kyber: 208.2, GJ21: 208.7, ABLR21: 372.1, ABFKSW20: 424.9, CheNgu12: 500.2 | 345.27 |
| red_shape_model | GSA: 201.5, LGSA: 201.5, ZGSA: 217.2 | 15.69 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 187.2, MATZOV(nn='list_decoding-dw'): 190.2, Kyber(nn='list_decoding-t_count'): 192.0, GJ21(nn='list_decoding-t_count'): 192.5, Kyber(nn='list_decoding-dw'): 195.1, GJ21(nn='list_decoding-dw'): 195.5, MATZOV(nn='list_decoding-naive_classical'): 195.8, MATZOV(nn='list_decoding-ge19'): 196.7, MATZOV(nn='list_decoding-classical'): 201.5, Kyber(nn='list_decoding-ge19'): 201.6, GJ21(nn='list_decoding-ge19'): 202.1, Kyber(nn='list_decoding-naive_classical'): 202.5, GJ21(nn='list_decoding-naive_classical'): 202.9, Kyber(nn='list_decoding-classical'): 208.2, GJ21(nn='list_decoding-classical'): 208.7, Kyber(nn='random_buckets-classical'): 236.5, GJ21(nn='random_buckets-classical'): 236.9, MATZOV(nn='random_buckets-classical'): 236.9, Kyber(nn='all_pairs-classical'): 269.7, MATZOV(nn='all_pairs-classical'): 270.4, GJ21(nn='all_pairs-classical'): 270.4 | 83.26 |
| conf.max_beta | 1024: 201.5, 1754: 201.5 | 0.00 |
| determinism | repeat#1: 201.5, repeat#2: 201.5 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- red_shape_model=CN11 [SIS.estimate]: silent-failure: estimator returned no successful attack (internal exception swallowed by batch_estimate catch_exceptions)

## ML-DSA-87

- Family: `SIS`; provenance: estimator/schemes.py Dilithium5_MSIS_StrUnf (Dilithium round-3 spec, Table 2 p.15, Eq. (8); ML-DSA = FIPS 204)
- Profile: `lite`; runs: 23 (errors: 1); wall time 335.3 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| lattice | 22 | 223.1 | 276.1 | 796.5 | 573.43 |
| **best attack across all knob settings** | 22 | 223.1 | 276.1 | 796.5 | **573.43** |
| **margin to NIST Cat5 (2^272)** | — | -48.9 | — | 524.5 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 223.1, ADPS16-quantum: 230.0, ADPS16-classical: 253.5, LaaMosPol14: 261.3, MATZOV: 276.1, Kyber: 283.0, GJ21: 283.7, BDGL16: 284.8, ABLR21: 577.3, ABFKSW20: 660.3, CheNgu12: 796.5 | 573.43 |
| red_shape_model | GSA: 276.1, LGSA: 276.1, ZGSA: 300.7 | 24.66 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 254.2, MATZOV(nn='list_decoding-dw'): 257.2, MATZOV(nn='list_decoding-classical'): 276.1, MATZOV(nn='all_pairs-classical'): 375.8 | 121.67 |
| conf.max_beta | 1024: 276.1, 1754: 276.1 | 0.00 |
| determinism | repeat#1: 276.1, repeat#2: 276.1 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- red_shape_model=CN11 [SIS.estimate]: silent-failure: estimator returned no successful attack (internal exception swallowed by batch_estimate catch_exceptions)

## Frodo640

- Family: `LWE`; provenance: estimator/schemes.py (FrodoKEM spec)
- Profile: `fast`; runs: 60 (errors: 7); wall time 2945.4 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 19 | 124.9 | 166.4 | 353.1 | 228.16 |
| bdd | 19 | 125.7 | 162.9 | 347.4 | 221.70 |
| bdd_hybrid | 19 | 125.7 | 162.9 | 347.4 | 221.70 |
| bdd_mitm_hybrid | 19 | 308.0 | 349.6 | 536.9 | 228.84 |
| dual | 23 | 129.8 | 173.0 | 364.7 | 234.92 |
| dual_hybrid | 18 | 124.6 | 164.3 | 261.5 | 136.91 |
| dual_hybrid_matzov | 14 | 154.1 | 164.9 | 213.0 | 58.87 |
| dual_hybrid_ejk20 | 14 | 169.3 | 171.2 | 1878.0 | 1708.68 |
| primal_usvp | 2 | 166.4 | 166.4 | 166.4 | 0.00 |
| **best attack across all knob settings** | 53 | 124.6 | 169.7 | 1878.0 | **1753.37** |
| **margin to NIST Cat1 (2^143)** | — | -18.4 | — | 1735.0 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 124.6, ADPS16-quantum: 128.3, ADPS16-classical: 140.3, LaaMosPol14: 153.3, MATZOV: 162.9, BDGL16: 166.4, Kyber: 169.7, GJ21: 169.7, ABLR21: 220.7, ABFKSW20: 239.8, CheNgu12: 261.5 | 136.91 |
| red_shape_model | GSA: 162.9, LGSA: 162.9, ZGSA: 163.1, CN11: 164.9 | 2.04 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 154.1, MATZOV(nn='list_decoding-dw'): 156.9, GJ21(nn='list_decoding-t_count'): 158.8, MATZOV(nn='list_decoding-naive_classical'): 159.3, GJ21(nn='list_decoding-dw'): 161.8, MATZOV(nn='list_decoding-ge19'): 162.8, MATZOV(nn='list_decoding-classical'): 164.3, GJ21(nn='list_decoding-naive_classical'): 165.6, GJ21(nn='list_decoding-ge19'): 167.6, GJ21(nn='list_decoding-classical'): 170.6, GJ21(nn='random_buckets-classical'): 190.6, MATZOV(nn='random_buckets-classical'): 190.6, MATZOV(nn='all_pairs-classical'): 213.0, GJ21(nn='all_pairs-classical'): 213.0 | 58.87 |
| opt_step | 1: 171.2, 2: 171.2, 4: 171.2, 8: 171.2, 16: 171.2 | 0.00 |
| success_probability | 0.51: 171.6, 0.90: 172.7, 0.99: 173.0, 0.999: 173.2 | 1.57 |
| mitm_optimization | False: 171.2, numerical: 1875.2, analytical: 1878.0 | 1706.82 |
| fft | True: 169.3, False: 171.2 | 1.87 |
| optimize_d | True: 166.4, False: 166.4 | 0.00 |
| conf.max_beta | 1024: 162.9, 1754: 162.9 | 0.00 |
| determinism | repeat#1: 162.9, repeat#2: 162.9 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- nn_search_cost=Kyber(nn='list_decoding-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-dw') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-ge19') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-t_count') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-naive_classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='all_pairs-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='random_buckets-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'

## Frodo976

- Family: `LWE`; provenance: estimator/schemes.py (FrodoKEM spec)
- Profile: `tiny`; runs: 70 (errors: 1); wall time 1852.9 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 6 | 227.5 | 228.7 | 234.3 | 6.76 |
| bdd | 6 | 225.2 | 225.2 | 228.1 | 2.95 |
| bdd_hybrid | 6 | 225.2 | 225.2 | 228.1 | 2.95 |
| bdd_mitm_hybrid | 6 | 534.5 | 535.4 | 536.4 | 1.89 |
| dual | 19 | 187.4 | 237.7 | 573.6 | 386.27 |
| dual_hybrid | 6 | 224.0 | 224.0 | 224.0 | 0.00 |
| dual_hybrid_matzov | 17 | 179.0 | 224.0 | 410.0 | 231.06 |
| dual_hybrid_ejk20 | 9 | 232.7 | 234.9 | 2726.0 | 2493.30 |
| primal_bdd | 11 | 182.6 | 231.6 | 564.0 | 381.42 |
| primal_usvp | 13 | 181.7 | 228.7 | 569.4 | 387.71 |
| **best attack across all knob settings** | 69 | 179.0 | 230.3 | 2726.0 | **2547.04** |
| **margin to NIST Cat3 (2^207)** | — | -28.0 | — | 2519.0 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 179.0, ADPS16-quantum: 184.1, ADPS16-classical: 201.5, LaaMosPol14: 212.6, MATZOV: 224.0, BDGL16: 229.5, GJ21: 230.3, Kyber: 244.2, ABLR21: 333.8, ABFKSW20: 366.6, CheNgu12: 410.0 | 231.06 |
| red_shape_model | GSA: 225.2, LGSA: 225.2, ZGSA: 225.2, CN11: 228.1 | 2.95 |
| nn_search_cost | MATZOV(nn='list_decoding-dw'): 211.0, MATZOV(nn='list_decoding-classical'): 224.0, MATZOV(nn='all_pairs-classical'): 295.2 | 84.17 |
| opt_step | 4: 234.9, 16: 234.9 | 0.00 |
| success_probability | 0.51: 236.4, 0.99: 237.7 | 1.29 |
| mitm_optimization | False: 234.9, numerical: 2721.7, analytical: 2726.0 | 2491.07 |
| fft | True: 232.7, False: 234.9 | 2.23 |
| optimize_d | True: 228.7, False: 228.7 | 0.00 |
| conf.max_beta | 1024: 224.0, 1754: 224.0 | 0.00 |
| determinism | repeat#1: 224.0, repeat#2: 224.0 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- red_cost_model=Kyber [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'

## Frodo1344

- Family: `LWE`; provenance: estimator/schemes.py (FrodoKEM spec)
- Profile: `tiny`; runs: 70 (errors: 1); wall time 630.7 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 6 | 290.8 | 291.5 | 299.1 | 8.25 |
| bdd | 6 | 287.5 | 287.9 | 291.5 | 4.05 |
| bdd_hybrid | 6 | 287.5 | 287.9 | 291.5 | 4.04 |
| bdd_mitm_hybrid | 6 | 724.8 | 729.1 | 731.8 | 7.09 |
| dual | 19 | 245.4 | 302.7 | 802.4 | 556.97 |
| dual_hybrid | 6 | 281.7 | 281.7 | 281.7 | 0.00 |
| dual_hybrid_matzov | 17 | 231.9 | 281.7 | 547.3 | 315.41 |
| dual_hybrid_ejk20 | 9 | 296.3 | 299.0 | 3314.0 | 3017.70 |
| primal_bdd | 11 | 239.9 | 295.8 | 801.1 | 561.24 |
| primal_usvp | 13 | 239.0 | 291.5 | 806.7 | 567.72 |
| **best attack across all knob settings** | 69 | 231.9 | 291.5 | 3314.0 | **3082.10** |
| **margin to NIST Cat5 (2^272)** | — | -40.1 | — | 3042.0 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 231.9, ADPS16-quantum: 238.4, ADPS16-classical: 261.0, LaaMosPol14: 267.2, MATZOV: 281.7, GJ21: 288.7, BDGL16: 289.3, Kyber: 308.8, ABLR21: 444.6, ABFKSW20: 488.3, CheNgu12: 547.3 | 315.41 |
| red_shape_model | LGSA: 287.5, ZGSA: 287.5, GSA: 287.9, CN11: 291.5 | 4.05 |
| nn_search_cost | MATZOV(nn='list_decoding-dw'): 263.2, MATZOV(nn='list_decoding-classical'): 281.7, MATZOV(nn='all_pairs-classical'): 373.9 | 110.76 |
| opt_step | 4: 299.0, 16: 299.0 | 0.00 |
| success_probability | 0.51: 301.9, 0.99: 302.7 | 0.87 |
| mitm_optimization | False: 299.0, numerical: 3309.7, analytical: 3314.0 | 3015.03 |
| fft | True: 296.3, False: 299.0 | 2.68 |
| optimize_d | True: 291.5, False: 291.5 | 0.00 |
| conf.max_beta | 1024: 281.7, 1754: 281.7 | 0.00 |
| determinism | repeat#1: 281.7, repeat#2: 281.7 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- red_cost_model=Kyber [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'

## NTRU-HRSS-701

- Family: `NTRU`; provenance: estimator/schemes.py NTRUHRSS701Enc (NTRU-HRSS round-3 submission)
- Profile: `fast`; runs: 19 (errors: 0); wall time 1770.9 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 19 | 121.0 | 161.5 | 338.8 | 217.78 |
| bdd | 19 | 120.9 | 157.5 | 330.0 | 209.14 |
| bdd_hybrid | 19 | 120.9 | 157.5 | 329.9 | 209.05 |
| bdd_mitm_hybrid | 19 | 233.8 | 238.1 | 296.2 | 62.32 |
| dsd | 19 | 146.8 | 190.2 | 433.6 | 286.84 |
| **best attack across all knob settings** | 19 | 120.9 | 157.5 | 296.2 | **175.27** |
| **margin to NIST Cat1 (2^143)** | — | -22.1 | — | 153.2 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 120.9, ADPS16-quantum: 124.6, ADPS16-classical: 137.2, LaaMosPol14: 148.1, MATZOV: 157.5, BDGL16: 160.7, Kyber: 164.3, GJ21: 164.3, ABLR21: 259.5, ABFKSW20: 285.1, CheNgu12: 296.2 | 175.27 |
| red_shape_model | LGSA: 157.5, ZGSA: 157.5, GSA: 158.6, CN11: 159.3 | 1.81 |
| conf.max_beta | 1024: 157.5, 1754: 157.5 | 0.00 |
| determinism | repeat#1: 157.5, repeat#2: 157.5 | 0.00 |

## Hawk-512

- Family: `LWE`; provenance: constructed: HAWK Specification v1.1 Table 4 (sigma_krsec=1.425, n=512, pk bit lengths q00/q01/q11 = 9/12/15); LIP->q-ary surrogate, see comment
- Profile: `fast`; runs: 60 (errors: 7); wall time 2701.7 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 19 | 78.6 | 116.3 | 197.1 | 118.43 |
| bdd | 19 | 79.6 | 113.6 | 192.9 | 113.32 |
| bdd_hybrid | 19 | 79.6 | 113.6 | 192.9 | 113.33 |
| bdd_mitm_hybrid | 19 | 175.0 | 212.7 | 294.0 | 118.98 |
| dual | 23 | 82.0 | 120.1 | 210.9 | 128.88 |
| dual_hybrid | 18 | 78.8 | 114.5 | 155.2 | 76.37 |
| dual_hybrid_matzov | 14 | 109.0 | 116.8 | 144.5 | 35.48 |
| dual_hybrid_ejk20 | 14 | 118.2 | 119.1 | 1237.0 | 1118.77 |
| primal_usvp | 2 | 116.3 | 116.3 | 116.3 | 0.00 |
| **best attack across all knob settings** | 53 | 78.6 | 119.1 | 1237.0 | **1158.36** |
| **margin to NIST Cat1 (2^143)** | — | -64.4 | — | 1094.0 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 78.6, ADPS16-quantum: 81.1, ADPS16-classical: 89.0, LaaMosPol14: 106.4, MATZOV: 113.6, BDGL16: 114.6, Kyber: 119.9, GJ21: 119.9, ABLR21: 137.5, ABFKSW20: 146.2, CheNgu12: 155.2 | 76.58 |
| red_shape_model | GSA: 113.6, LGSA: 113.6, ZGSA: 113.6, CN11: 114.4 | 0.80 |
| nn_search_cost | MATZOV(nn='list_decoding-t_count'): 109.0, MATZOV(nn='list_decoding-naive_classical'): 109.5, MATZOV(nn='list_decoding-dw'): 111.7, GJ21(nn='list_decoding-t_count'): 113.0, MATZOV(nn='list_decoding-classical'): 114.5, GJ21(nn='list_decoding-naive_classical'): 115.6, GJ21(nn='list_decoding-dw'): 116.0, MATZOV(nn='list_decoding-ge19'): 117.5, GJ21(nn='list_decoding-classical'): 120.6, GJ21(nn='list_decoding-ge19'): 122.3, GJ21(nn='random_buckets-classical'): 131.3, MATZOV(nn='random_buckets-classical'): 131.3, MATZOV(nn='all_pairs-classical'): 144.5, GJ21(nn='all_pairs-classical'): 144.5 | 35.48 |
| opt_step | 1: 119.1, 2: 119.1, 4: 119.1, 8: 119.1, 16: 119.1 | 0.00 |
| success_probability | 0.51: 118.8, 0.90: 120.1, 0.99: 120.1, 0.999: 120.4 | 1.56 |
| mitm_optimization | False: 119.1, numerical: 1236.5, analytical: 1237.0 | 1117.92 |
| fft | True: 118.2, False: 119.1 | 0.85 |
| optimize_d | True: 116.3, False: 116.3 | 0.00 |
| conf.max_beta | 1024: 113.6, 1754: 113.6 | 0.00 |
| determinism | repeat#1: 113.6, repeat#2: 113.6 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- nn_search_cost=Kyber(nn='list_decoding-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-dw') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-ge19') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-t_count') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='list_decoding-naive_classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='all_pairs-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'
- nn_search_cost=Kyber(nn='random_buckets-classical') [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'

## Hawk-1024

- Family: `LWE`; provenance: constructed: HAWK Specification v1.1 Table 4 (sigma_krsec=1.974, n=1024, pk bit lengths q00/q01/q11 = 10/14/17); LIP->q-ary surrogate, see comment
- Profile: `tiny`; runs: 70 (errors: 1); wall time 1826.3 s
- Determinism check: identical configuration re-run → identical outputs (no diffs)

| attack | runs | min log2 | median log2 | max log2 | spread |
|---|---|---|---|---|---|
| usvp | 6 | 217.6 | 218.5 | 223.5 | 5.96 |
| bdd | 6 | 215.3 | 215.3 | 217.8 | 2.51 |
| bdd_hybrid | 6 | 215.3 | 215.3 | 217.8 | 2.51 |
| bdd_mitm_hybrid | 6 | 497.4 | 502.9 | 502.9 | 5.54 |
| dual | 19 | 177.3 | 226.6 | 537.3 | 359.92 |
| dual_hybrid | 6 | 213.8 | 213.8 | 213.8 | 0.00 |
| dual_hybrid_matzov | 17 | 169.6 | 213.8 | 387.5 | 217.83 |
| dual_hybrid_ejk20 | 9 | 222.3 | 224.0 | 2729.0 | 2506.71 |
| primal_bdd | 11 | 173.1 | 221.4 | 527.2 | 354.06 |
| primal_usvp | 13 | 172.2 | 218.5 | 531.9 | 359.67 |
| **best attack across all knob settings** | 69 | 169.6 | 220.5 | 2729.0 | **2559.37** |
| **margin to NIST Cat5 (2^272)** | — | -102.4 | — | 2457.0 | — |

### Isolated knob effects (best-attack cost per knob value)

| knob | values (best influenced-attack log2) | spread |
|---|---|---|
| red_cost_model | ChaLoy21: 169.6, ADPS16-quantum: 174.4, ADPS16-classical: 190.8, LaaMosPol14: 203.1, MATZOV: 213.8, BDGL16: 219.1, GJ21: 220.5, Kyber: 233.1, ABLR21: 318.0, ABFKSW20: 348.6, CheNgu12: 387.5 | 217.83 |
| red_shape_model | GSA: 215.3, LGSA: 215.3, ZGSA: 215.3, CN11: 217.8 | 2.51 |
| nn_search_cost | MATZOV(nn='list_decoding-dw'): 202.0, MATZOV(nn='list_decoding-classical'): 213.8, MATZOV(nn='all_pairs-classical'): 281.9 | 79.85 |
| opt_step | 4: 224.0, 16: 224.0 | 0.00 |
| success_probability | 0.51: 225.4, 0.99: 226.6 | 1.15 |
| mitm_optimization | False: 224.0, numerical: 2725.2, analytical: 2729.0 | 2505.00 |
| fft | True: 222.3, False: 224.0 | 1.71 |
| optimize_d | True: 218.5, False: 218.5 | 0.00 |
| conf.max_beta | 1024: 213.8, 1754: 213.8 | 0.00 |
| determinism | repeat#1: 213.8, repeat#2: 213.8 | 0.00 |

### Failed runs (logged, excluded from aggregates)

- red_cost_model=Kyber [LWE.dual_matzov]: TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'

## Headline spread numbers (falsifier check for H1)

| scheme | runs | best-attack min (all knobs) | min (classical models) | min (modern gate-model family) | spread (bits) | NIST cat | margin of min (classical) |
|---|---|---|---|---|---|---|---|
| Kyber512 | 60 | 102.8 | 102.8 | 131.8 | 96.13 | Cat1 | -40.2 |
| Kyber768 | 60 | 155.7 | 155.7 | 183.4 | 157.56 | Cat3 | -51.3 |
| Kyber1024 | 36 | 215.4 | 215.4 | 243.1 | 243.40 | Cat5 | -56.6 |
| ML-DSA-44 | 40 | 107.2 | 107.2 | 140.2 | 204.74 | Cat1 | -35.8 |
| ML-DSA-65 | 40 | 155.0 | 155.0 | 187.2 | 345.27 | Cat3 | -52.0 |
| ML-DSA-87 | 23 | 223.1 | 223.1 | 254.2 | 573.43 | Cat5 | -48.9 |
| Frodo640 | 60 | 124.6 | 124.6 | 154.1 | 1753.37 | Cat1 | -18.4 |
| Frodo976 | 70 | 179.0 | 179.0 | 224.0 | 2547.04 | Cat3 | -28.0 |
| Frodo1344 | 70 | 231.9 | 231.9 | 281.7 | 3082.10 | Cat5 | -40.1 |
| NTRU-HRSS-701 | 19 | 120.9 | 120.9 | 157.5 | 175.27 | Cat1 | -22.1 |
| Hawk-512 | 60 | 78.6 | 78.6 | 109.0 | 1158.36 | Cat1 | -64.4 |
| Hawk-1024 | 70 | 169.6 | 169.6 | 213.8 | 2559.37 | Cat5 | -102.4 |

Reading: 'min (all knobs)' includes quantum cost models and legacy/asymptotic models; 'min (classical models)' excludes ADPS16-quantum and depth-width (dw) quantum NN submodels; 'min (modern gate-model family)' restricts to BDGL16/Kyber/GJ21/MATZOV — the models used in current practice. The margin column compares the classical-only minimum against the NIST category bound. The spread column is H1's object: variation induced purely by internal modeling choices at fixed scheme parameters.

## Grid sizes and reductions (honest-coverage disclosure)

Three sweep profiles were used, driven by per-run wall time on this machine:

- **fast** (60 runs/scheme; 40 for SIS): full grid — 11 reduction-cost models over the
  all-attacks estimate, 4 shape simulators, 21 NN-submodel runs, opt_step ∈ {1,2,4,8,16},
  success_probability ∈ {0.51,0.90,0.99,0.999} on dual + dual-hybrid, mitm/fft/optimize_d
  grids, conf.max_beta grid, determinism pair.  Used for Kyber512, Kyber768, ML-DSA-44,
  ML-DSA-65, Frodo640, Hawk-512.
- **lite** (36 runs; 23 for SIS): NN submodels restricted to MATZOV base with 4 submodels,
  opt_step ∈ {4,16}, success_probability ∈ {0.51,0.99}.  Used for Kyber1024, ML-DSA-87.
- **tiny** (70 runs, mostly cheap per-attack calls): the 11 reduction-cost models are
  swept on the per-attack calls (primal_usvp, primal_bdd, dual, dual_hybrid_matzov)
  instead of 11 full all-attacks estimates; NN restricted to MATZOV × 3 submodels;
  one default full estimate retained so the hybrid vectors are still recorded.  Used for
  Frodo976, Frodo1344, Hawk-1024.

Per-scheme profile is recorded in each results JSON (`meta.profile`) and each run record.

## Knobs not exposed by the estimator API (reported, not approximated)

The following knobs asked for in the project spec do not exist in the estimator's API. They are listed here verbatim rather than approximated:

- **memory_cost_model (RAM vs gate models as a switchable knob)** — Not exposed. The estimator reports memory per run as the 'mem' field (elements mod q; Cost.register_impermanent in lwe_dual.py/lwe_primal.py). RAM-vs-gate costing is not a switchable knob; it enters implicitly through the reduction-cost class (RC.Kyber/GJ21/MATZOV embed memory-dependent gate costing and their 't_count'/'naive' NN submodels count gates) and through the ADPS16 vs gate-model choice.  We therefore record 'mem' for every run and let the red_cost_model / nn_search_cost sweeps stand in for the memory-model axis.
- **optimizer seed** — Not exposed: all optimizers (util.local_minimum, util.early_abort_range) are deterministic gradient/binary searches with no RNG entry point.  Multistart is emulated via opt_step / optimize_d / success_probability sweeps.
- **float tolerance / numerical precision** — Not exposed: sage's RR has fixed 53-bit precision; the estimator accepts no precision or tolerance argument anywhere in its public API.
- **early_abort_range patience / step functions (dual attacks)** — Hard-coded in lwe_dual.py (~line 662-670: patience=3, step functions fixed); not a parameter.
- **dual-attack red_shape_model** — LWE.dual / LWE.dual_hybrid do not accept a shape model (fixed GSA internally); only primal attacks and SIS accept red_shape_model.
- **CBA (cost-of-BKZ-with-abort) tuning** — The estimator has no CBA-style optimizer; its optimizers are local_minimum/early_abort_range with the knobs above.
- **dual-attack optimizer knobs on the default-path dual attack** — Naming discovery: `LWE.dual_hybrid` (and the 'dual_hybrid' attack of LWE.estimate) is `lwe_dual.matsov`, the MATZOV-FFT dual attack, whose optimizer ranges (early_abort step functions, local_minimum precision=1) are hard-coded; opt_step/mitm/fft exist only on the EspJouKha20 dual-hybrid (estimator.lwe_dual.dual_hybrid), which is NOT part of LWE.estimate's default suite in this HEAD. Both are swept.
- **RC.Kyber x dual attacks compatibility** — FINDING (estimator bug): RC.Kyber cannot cost the dual attacks in this HEAD — dual_hybrid calls short_vectors(sieve_dim=...) but Kyber.short_vectors() lacks that kwarg (reduction.py ~813), so LWE.estimate drops the dual_hybrid vector whenever red_cost_model=RC.Kyber(*). Logged as missing attack, not fabricated.

## Modeling caveats

- **Hawk-512 / Hawk-1024** are *not* expressible in the estimator: their key security is an instance of the (Gram) lattice-isomorphism problem, and the HAWK specification (v1.1, Table 4 and Sec. 4.1) states the NTRU modulus is one, i.e. there is no q-ary instance. We estimate a clearly-labelled q-ary surrogate built from the specification's own numbers (modulus = coarsest pk-storage modulus 2^15 / 2^17, noise σ_krsec = 1.425 / 1.974, see trust/schemes_conf.py for the full citation). Treat Hawk absolute costs as surrogate outputs; the knob *spread* (H1's object) is well defined regardless.
- **ML-DSA-44/65/87**: the estimator models ML-DSA's unforgeability as MSIS (SISParameters, strong-unforgeable instances) per its own schemes.py, citing the Dilithium round-3 specification. ML-DSA has no LWE-structured attack surface in the estimator, so the sensitivity sweep for these schemes runs over the SIS attack suite (lattice, large_norm), which exposes fewer optimizer knobs than the LWE suite; this asymmetry is inherent to the estimator, not the harness.
- The dual attacks ignore red_shape_model (hard-coded GSA internally), and early_abort_range patience/step are hard-coded; see the not-exposed list above.
