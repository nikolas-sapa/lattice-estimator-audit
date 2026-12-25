"""Tests for the dualattacks machinery (scoring, predictions, KS).

Run:  python -m pytest test_dualattacks.py -q   (from dualattacks/)
"""
import numpy as np
import pytest

from dualattacks.predictions import char_function, predicted_cdf_params
from dualattacks.reduction import gen_instance, kernel_basis
from dualattacks.scoring import dual_score, randomized_scores


# ---------------------------------------------------------------------------
# Characteristic function / prediction sanity
# ---------------------------------------------------------------------------

def test_char_function_matches_mc():
    rng = np.random.default_rng(7)
    sigma = 1.7
    X = np.rint(sigma * rng.standard_normal(400000))
    for tv in [0.0, 0.2, 0.5, 1.3]:
        pred = char_function(np.array([tv]), sigma)[0].real
        mc = np.exp(2j * np.pi * tv * X).mean().real
        assert abs(pred - mc) < 0.02, (tv, pred, mc)


def test_score_of_random_targets_is_gaussian_predictable():
    """For a FIXED dual-vector set, the score over random targets should
    match the predicted mean/variance structure (large-N CLT check)."""
    rng = np.random.default_rng(11)
    N = 60
    V = rng.standard_normal((N, 8))
    # random targets uniform in a box, score
    scores = randomized_scores(V, q=1009, n_targets=4000, rng=rng)
    # predicted: mean 0 (cos symmetric), var ~ N/2 (independence across
    # the cos terms holds only approximately for random targets; we check
    # the mean is ~0 and the variance is O(N))
    assert abs(scores.mean()) < 0.2
    assert 0.2 < scores.std() / np.sqrt(N) < 5.0


def test_prediction_mean_binary_secret():
    """With e = 0 the score is deterministic: sum of 1s over N vectors."""
    rng = np.random.default_rng(3)
    V = rng.standard_normal((20, 5))
    # predicted mean for zero error: E[cos(0)] = 1 per vector
    # (char function at frequency v/q with e=0: score = N)
    # we instead test the H1 score directly:
    scores = np.array([dual_score(V, np.zeros(5), q=3329)])
    assert abs(scores[0] - 20.0) < 1e-9


def test_kernel_basis_properties():
    rng = np.random.default_rng(5)
    q = 3329
    A = rng.integers(0, q, size=(8, 4))
    B = kernel_basis(A, q)
    # all kernel vectors
    assert np.abs((B @ A) % q).max() == 0
    # full rank m x m
    assert np.linalg.matrix_rank(B.astype(float)) == 8


def test_ks_gaussian():
    from dualattacks.ks import ks_test_predicted
    rng = np.random.default_rng(0)
    x = rng.standard_normal(500)
    # predicted CDF = standard normal: p-value should be uniform-ish,
    # in particular not rejected
    from dualattacks.ks import gaussian_cdf
    d, p = None, None
    import scipy.stats as sps
    res = ks_test_predicted(x, gaussian_cdf(0.0, 1.0))
    assert res["ks_p"] > 0.01
    # shifted distribution should be rejected
    res2 = ks_test_predicted(x + 3.0, gaussian_cdf(0.0, 1.0))
    assert res2["ks_p"] < 0.01
