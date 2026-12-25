# Upstream bug report DRAFT — do not post without authorization
Target: github.com/malb/lattice-estimator (new issue)
Title: RC.Kyber cannot cost dual attacks — LWE.estimate silently drops dual_hybrid under RC.Kyber

## Summary
`RC.Kyber` (the cost model implementing the Kyber submission's own estimates) raises
`TypeError: Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'`
when used with any dual-style attack, because `estimator/reduction.py::Kyber.short_vectors`
does not accept the `sieve_dim` kwarg that `estimator/lwe_dual.py:605` (MATZOV/dual_hybrid path) passes.

## Impact
- Direct call `LWE.dual_hybrid(params, red_cost_model=RC.Kyber)` raises loudly (fine).
- But `LWE.estimate(params, red_cost_model=RC.Kyber)` catches the per-attack failure, prints one stderr line, and **silently omits dual_hybrid (and dual_hybrid_ejk20) from the returned dict**. A user auditing with RC.Kyber sees usvp/bdd/dual only and can wrongly conclude a larger security margin: on Kyber512, the dropped dual_hybrid is ≈2^139.7 (default knobs) vs. the reported bdd ≈2^146.8 — a ~7-bit overestimate of the best-attack cost in the reported summary.

## Minimal repro (HEAD 2026-12-24)
```python
from estimator import *
from estimator.schemes import Kyber512
r = LWE.estimate(Kyber512, red_cost_model=RC.Kyber, deny_list=('arora-gb','bkw'))
# stderr: "Algorithm ... failed with Kyber.short_vectors() got an unexpected keyword argument 'sieve_dim'"
print(list(r.keys()))  # ['usvp','bdd','bdd_hybrid','bdd_mitm_hybrid','dual']  <- no dual_hybrid
```
And directly: `LWE.dual_hybrid(Kyber512, red_cost_model=RC.Kyber)` → TypeError at lwe_dual.py:605.

## Suggested fixes (either)
1. Implement `sieve_dim` (and whatever else dual calls pass) in `Kyber.short_vectors`.
2. At minimum: make `LWE.estimate` raise or return the failed-attack list instead of silently omitting attacks whose cost evaluation errored (stderr-only reporting loses the failure in pipelines).

Found during a systematic sensitivity audit of the estimator (full-knob sweeps over ML-KEM/ML-DSA/FrodoKEM/NTRU/Hawk); happy to share the audit artifact.
