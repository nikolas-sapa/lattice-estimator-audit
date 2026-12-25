"""dualattacks.scoring — distinguisher score computation.

Primary score (matches the Ducas–Pulles / MATZOV setting for a fixed
dual-vector set W):

    S = sum_i cos(2*pi*<v_i, t> / q)

where v_i are the dual (kernel) lattice vectors and t the target
(here: the error vector e of the LWE instance, i.e. the score of the
correct-guess event; the all-zero-score baseline is the uniform case).

We also provide the exact same statistic evaluated on a scrambled
target (a uniformly random point in Z_q^n) as the H0 control.
"""
from __future__ import annotations

import numpy as np


def dual_score(vectors: np.ndarray, target: np.ndarray, q: int) -> float:
    """S = sum_i cos(2*pi*<v_i, t> / q)  for dual vectors v_i (rows)."""
    z = vectors @ np.asarray(target, dtype=np.float64)
    return float(np.sum(np.cos(2.0 * np.pi * z / q)))


def score_sum(vectors: np.ndarray, target: np.ndarray, q: int) -> float:
    """Alias of dual_score (kept for API clarity in the grid runner)."""
    return dual_score(vectors, target, q)


def randomized_scores(vectors: np.ndarray, q: int, n_targets: int,
                      rng: np.random.Generator) -> np.ndarray:
    """Empirical score distribution for uniformly random targets.

    Returns an array of scores S(t) for n_targets independent uniform
    random targets t in [0, q)^{dim}.  Used as the H0 control and to
    validate the predicted score CDF machinery.
    """
    dim = vectors.shape[1]
    t = rng.integers(0, q, size=(n_targets, dim))
    # z = V t^T for all targets: shape (n_targets,)
    z = t.dot(np.asarray(vectors, dtype=np.float64).T)
    scores = np.sum(np.cos(2.0 * np.pi * z / q), axis=1)
    return scores
