"""dualattacks.reduction — LWE instance generation and dual-basis reduction.

Conventions
-----------
* Instance: b = A s + e (mod q), A in Z_q^{m x n}, m = 4n (default).
* Dual distinguishers need short vectors of the "orthogonal" lattice

      L = { v in Z^m : v A = 0 (mod q) }.

  We compute an exact basis of L (see kernel_basis), BKZ-reduce it, and
  return the reduced basis rows as candidate dual vectors.

Seeding: all randomness flows from a single numpy Generator seeded by
the caller; the reduction is deterministic given the basis.
"""
from __future__ import annotations

import numpy as np

from fpylll import IntegerMatrix, LLL, BKZ


# ---------------------------------------------------------------------------
# Instance generation
# ---------------------------------------------------------------------------

def sample_secret(n: int, dist: str, rng: np.random.Generator) -> np.ndarray:
    """Sample a secret vector.

    dist="binary": i.i.d. uniform {0, 1}.
    dist="cbd":    centred-binomial-style secret: sum of two uniform bits
                   minus sum of two uniform bits per coordinate
                   (eta = 2 CBD, values in {-2, ..., 2}).
    """
    if dist == "binary":
        return rng.integers(0, 2, size=n).astype(np.int64)
    if dist == "cbd":
        b1 = rng.integers(0, 2, size=n)
        b2 = rng.integers(0, 2, size=n)
        b3 = rng.integers(0, 2, size=n)
        b4 = rng.integers(0, 2, size=n)
        return (b1 + b2 - b3 - b4).astype(np.int64)
    raise ValueError(f"unknown secret dist {dist!r}")


def gen_instance(n: int, q: int, sigma: float, seed: int, dist: str = "binary"):
    """Generate LWE instance b = A s + e (mod q).

    A: m x n uniform in Z_q with m = 4n; e: rounded discrete Gaussian
    (round(sigma * Z)); s: secret as above.

    Returns (A, s, e, b).
    """
    rng = np.random.default_rng(seed)
    m = 4 * n
    A = rng.integers(0, q, size=(m, n)).astype(np.int64)
    s = sample_secret(n, dist, rng)
    e = np.rint(sigma * rng.standard_normal(m)).astype(np.int64)
    b = (A.dot(s) + e) % q
    return A, s, e, b


# ---------------------------------------------------------------------------
# Kernel lattice basis
# ---------------------------------------------------------------------------

def kernel_basis(A: np.ndarray, q: int) -> np.ndarray:
    """Exact basis (rows) of L = { v in Z^m : v A = 0 (mod q) }.

    Algorithm:
      1. The kernel module K = { x in Z_q^m : x A = 0 } is computed by
         Gaussian elimination mod q on the transposed system.
      2. L is generated over Z by the lifts of a K-basis together with
         the vectors q e_i (i = 1..m): every v with vA = 0 (mod q)
         decomposes as v = k + q w with k in the K-span.
      3. The row-HNF of that generating set is a true basis of L.
    """
    import sympy

    m, n = A.shape
    # --- kernel module of the map v -> vA over Z_q ----------------------
    ker = _nullspace_mod_q(np.array(A, dtype=np.int64), q)

    # --- generating set: kernel lifts + q e_i ---------------------------
    rows = [list(map(int, kv)) for kv in ker]
    for i in range(m):
        row = [0] * m
        row[i] = q
        rows.append(row)

    # --- HNF of the generating set (row style) --------------------------
    return _row_hnf(rows, m)


def _nullspace_mod_q(A: np.ndarray, q: int):
    """Basis of { x in Z_q^m : x A = 0 } for A an m x n integer matrix.

    Implemented by elimination on A^T (n x m): the nullspace of A^T.
    Returns a list of integer vectors (length m).
    """
    m, n = A.shape
    M = np.array(A.T, dtype=np.int64) % q  # n x m
    pivots = []
    r = 0
    for c in range(m):
        pr = None
        for i in range(r, n):
            if M[i, c] % q != 0:
                pr = i
                break
        if pr is None:
            continue
        M[[r, pr]] = M[[pr, r]]
        inv = pow(int(M[r, c]) % q, -1, q)
        M[r] = (M[r] * inv) % q
        for i in range(n):
            if i != r and M[i, c] % q != 0:
                f = M[i, c] % q
                M[i] = (M[i] - f * M[r]) % q
        pivots.append(c)
        r += 1
    # free columns -> kernel basis vectors (standard RREF reading)
    free = [c for c in range(m) if c not in set(pivots)]
    basis = []
    for c in free:
        x = [0] * m
        x[c] = 1
        for j, pc in enumerate(pivots):
            x[pc] = (-M[j, c]) % q
        basis.append([int(v) for v in x])
    return basis


def _row_hnf(rows, m: int) -> np.ndarray:
    """Row-style HNF of integer row vectors (via sympy column HNF)."""
    import sympy
    from sympy.matrices.normalforms import hermite_normal_form

    M = sympy.Matrix(rows)  # k x m
    H = hermite_normal_form(M.T)
    B = np.array(H.T.tolist(), dtype=np.int64)
    keep = np.any(B != 0, axis=1)
    return B[keep]


# ---------------------------------------------------------------------------
# Reduction
# ---------------------------------------------------------------------------

def reduce_basis(B: np.ndarray, block_size: int = 20,
                 float_type: str = "double",
                 max_loops: int = 0) -> np.ndarray:
    """BKZ-reduce an integer basis (rows = basis vectors).

    Uses fpylll BKZ after an LLL warm start.  Returns the reduced basis
    (same number of rows, integer entries).

    float_type: GSO float type for the BKZ call ("double" default).
    If the C-side tour loop aborts numerically (fplll's "infinite loop
    in babai"), the python tour implementation is used as a fallback.
    """
    M = IntegerMatrix.from_matrix([[int(x) for x in row] for row in B])
    # At larger kernel dimensions the double-precision GSO hits fplll's
    # "infinite loop in babai" abort, which at BKZ-20 depth is a C++-level
    # std::runtime_error that terminates the process (uncatchable in Python).
    # Prevention: use extended precision for large dims (validated 2026-12-25
    # at n=90, kernel dim 360, where double aborts deterministically).
    # LLL: no explicit float_type - the fplll wrapper auto-escalates
    # precision (explicit types are rejected with "requires float_type==None").
    LLL.reduction(M)
    try:
        _ft = "long double" if max(B.shape) >= 300 else float_type
        try:
            BKZ.reduction(M, BKZ.Param(block_size=block_size,
                                       strategies=BKZ.DEFAULT_STRATEGY,
                                       flags=BKZ.AUTO_ABORT,
                                       max_loops=max_loops or 20),
                          float_type=_ft)
        except Exception:
            from fpylll.algorithms.bkz2 import BKZReduction
            bkz = BKZReduction(M)
            bkz(BKZ.Param(block_size=block_size,
                          strategies=BKZ.DEFAULT_STRATEGY,
                          flags=BKZ.AUTO_ABORT,
                          max_loops=max_loops or 20))
    except Exception as _bkz_err:
        # fpylll raises util.ReductionError ("infinite loop in babai") at
        # larger dims, not RuntimeError; both must trigger the python-tour
        # fallback (documented in run_seed_sieve --help and VALIDITY.md).
        from fpylll.algorithms.bkz2 import BKZReduction
        bkz = BKZReduction(M)
        bkz(BKZ.Param(block_size=block_size,
                      strategies=BKZ.DEFAULT_STRATEGY,
                      flags=BKZ.AUTO_ABORT,
                      max_loops=max_loops or 20))
    out = np.zeros((k := B.shape[0], B.shape[1]), dtype=np.int64)
    for i in range(k):
        for j in range(B.shape[1]):
            out[i, j] = int(M[i, j])
    return out


# ---------------------------------------------------------------------------
# Independent-stream instance generation (added 2026-12-25)
# ---------------------------------------------------------------------------
#
# WARNING (found by the 2026-12-25 within-db audit, see VALIDITY.md §5.2):
# gen_instance draws A, s AND e from ONE rng stream seeded by `seed`.  For
# the SAME seed, the binary and cbd variants share A (hence the identical
# sieve db) and their errors share most of their underlying normal draws
# (measured: 102/160 identical values at n=40 — the cbd secret consumes only
# slightly more of the stream before e is drawn).  Cross-dist runs at the
# same seed are therefore PARTIALLY DUPLICATED samples, not independent
# replicates; treating them as independent invalidates the nominal
# chi-square/jackknife error bars (this produced the sub-1 pooled-ratio
# artifacts).  Use gen_instance_independent for new experiments.

def gen_instance_independent(n: int, q: int, sigma: float, seed: int,
                             dist: str = "binary"):
    """Like gen_instance, but A, s, e come from three INDEPENDENT streams,
    so distinct (seed, dist) choices give fully independent draws."""
    s_rng = np.random.default_rng((seed, 1))
    e_rng = np.random.default_rng((seed, 2))
    A_rng = np.random.default_rng((seed, 3))
    m = 4 * n
    A = A_rng.integers(0, q, size=(m, n)).astype(np.int64)
    s = sample_secret(n, dist, s_rng)
    e = np.rint(sigma * e_rng.standard_normal(m)).astype(np.int64)
    b = (A.dot(s) + e) % q
    return A, s, e, b
