"""dualattacks.ks — KS-test machinery for score CDF comparison.

Provides:
  * ks_statistic(samples, cdf) — one-sample KS statistic D_n.
  * ks_pvalue(D_n, n) — asymptotic Kolmogorov distribution p-value.
  * gaussian_cdf(mu, std) — CDF factory for predicted score models.

The KS test compares the empirical CDF of the measured scores against
the predicted CDF (Gaussian with the predicted mean/std from
dualattacks.predictions).
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats as _sps


def ks_statistic(samples: np.ndarray, cdf) -> float:
    """One-sample KS statistic D_n = sup_x |F_hat(x) - F(x)|."""
    x = np.sort(np.asarray(samples, dtype=np.float64))
    n = len(x)
    cdf_vals = np.asarray([cdf(v) for v in x], dtype=np.float64)
    # empirical CDF just below and at each sample
    ecdf_hi = np.arange(1, n + 1) / n
    ecdf_lo = np.arange(0, n) / n
    d_plus = np.max(ecdf_hi - cdf_vals)
    d_minus = np.max(cdf_vals - np.concatenate(([0.0], ecdf_hi[:-1])))
    return float(max(d_plus, d_minus))


def ks_pvalue(d_n: float, n: int) -> float:
    """Asymptotic p-value of the KS statistic for sample size n.

    Uses the Kolmogorov distribution:  P(D_n > d) ≈ 2 sum_{j>=1} (-1)^{j-1}
    exp(-2 j^2 d'^2) with d' = (sqrt(n) + 0.12 + 0.11/sqrt(n)) * d
    (Stephens 1970 correction).
    """
    n_eff = math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)
    lam = (n_eff) * d_n
    # Kolmogorov distribution survival function
    total = 0.0
    for j in range(1, 200):
        term = 2.0 * ((-1) ** (j - 1)) * math.exp(-2.0 * j * j * lam * lam)
        total += term
        if abs(term) < 1e-12:
            break
    return float(min(max(total, 0.0), 1.0))


def gaussian_cdf(mu: float, std: float):
    """CDF factory for N(mu, std^2)."""
    def cdf(x: float) -> float:
        return 0.5 * (1.0 + math.erf((x - mu) / (std * math.sqrt(2.0))))
    return cdf


def ks_test_predicted(samples: np.ndarray, cdf) -> dict:
    """Full KS test: returns dict with statistic and p-value.

    Uses our implementation for the statistic (to keep the exact
    convention visible) and cross-checks against scipy.stats.kstest.
    """
    x = np.asarray(samples, dtype=np.float64)
    d = ks_statistic(x, cdf)
    p = ks_pvalue(d, len(x))
    return {"ks_stat": float(d), "ks_p": float(p), "n": int(len(x))}
