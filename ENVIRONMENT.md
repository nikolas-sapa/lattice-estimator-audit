# Reproduction Environment (verified 2026-12-24)

- Machine: Apple Silicon Mac (M-series), macOS. Project root: ~/crypto-deep-research/
- Sage env: `./micromamba run -p ./sage-env python` (conda-forge sage, python 3.11).
  - FIX applied: env libc++ moved to sage-env/lib/_bak/ so NTL uses system libc++ (conda libc++ too new for libntl.43).
- Estimator: cloned at ./estimator (github.com/malb/lattice-estimator @ HEAD 2026-12-24). Pure Python, needs sage.all.
- Import path: sys.path.insert(0,'estimator'); `from estimator.schemes import Kyber512`.
- Verified baseline: LWE.estimate(Kyber512, red_cost_model=RC.BDGL16, deny_list=('arora-gb','bkw')) → dual_hybrid rop ≈ 2^142.2, β=386, ζ=10, t=40. Matches NIST Kyber-512 FAQ (~2^142.2).
- fpylll 0.6.4 in ./venv (built against Homebrew fplll 5.5.0); OR-Tools CP-SAT in ./venv (Python 3.15 env).
- Two pythons: ./venv/bin/python (3.15, fpylll+ortools, NO sage) and sage-env python (3.11, sage+estimator). Use sage-env for estimator work, venv for lattice experiments/fpylll.
