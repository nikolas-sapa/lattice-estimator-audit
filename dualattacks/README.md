# dualattacks — Phase B adjudication experiments

Machinery for the pre-registered Phase B experiments (see
`PHASE-B-SPEC.md` in the repository root): measuring which
score-prediction model matches the behaviour of dual-style
distinguishers.

## Contents

- `predictions.py` — M1 (MATZOV-style independence heuristic) and M2
  (Ducas–Pulles corrected model, ePrint 2023/1850) predicted score CDF
  parameters.
- `reduction.py` — LWE instance generation (binary + CBD secrets) and
  BKZ-based dual-basis reduction (fpylll).
- `scoring.py` — distinguisher score computation.
- `ks.py` — KS-test machinery for predicted-vs-empirical CDFs.
- `run_grid.py` — the pre-registered grid runner.
- `results/` — per-point JSON records + this README's siblings.

## g6k status

The sieve-regime experiments (g6k) were attempted and are NOT used in
the current grid:

- `pip install g6k` does not resolve to a usable wheel on this
  machine (Python 3.15 arm64; the PyPI sdist fails its build).
- A source build from github.com/fplll/g6k **does compile and pass its
  sieve smoke test** on arm64 after patching:
  - `kernel/simd.h` / `kernel/bdgl_sieve.cpp`: guard `#include
    <immintrin.h>` behind `G6K_NO_IMMINTRIN` (x86-only header),
  - `kernel/simd.inl`: replace GCC-vector `__builtin_shuffle` paths
    (clang-compatible runtime-index shuffles),
  - `kernel/fht_lsh.cpp`: VLA initialisation fix,
  - build needs `CXX=clang++ -std=c++17` and gmp paths from Homebrew.
  The working tree lives in the session scratch (not committed here);
  re-derive with `bootstrap.sh`-style steps if needed.
- The pre-registered grid in this package therefore runs in the
  **non-sieve regime** (BKZ-reduced dual bases, fpylll only); sieve-
  regime adjudication is future work (see VALIDITY.md caveats).
