"""dualattacks.predictions — predicted score CDF parameters.

Models the statistic

    S = sum_{i=1}^{N} cos(2*pi*<v_i, t> / q)

with v_i the dual (kernel) vectors and the LWE error e distributed as a
rounded Gaussian: e_j = round(sigma * Z_j), Z_j standard normal.

M1 — MATZOV-style independence heuristic (MATZOV 2022; Guo–Johansson
     2021 lineage; the model implicitly assumed by the estimator's
     default `dual_hybrid` analysis):
       mean = exact first moment  E[cos(2*pi*<v_i, e>/q)]  summed over i,
       var  = N/2  (each cos term treated as an independent unit-scale
              random variable; the classic independence heuristic).

M2 — Ducas–Pulles corrected model (ePrint 2023/1850, "Accurate Score
     Prediction for Dual-Sieve Attacks", Ducas & Pulles; J. Cryptol.
     39(1), 2026):
       same first moment, but the variance uses the exact second
       moment of the score terms (their Section 3 analysis):
         Var(S) = sum_i ( E[cos_i^2] - E[cos_i]^2 )
       with E[cos_i^2] = 1/2 + 1/2 * E[cos(4*pi*<v_i, e>/q)] evaluated
       exactly for the rounded-Gaussian error (double-angle identity).

Both readings are implemented as stated; the grid runner reports which
matches the measured score distribution.

------------------------------------------------------------------------------
REAL JOINT MODELS (added 2026-12-25 after adversarial review, F1)

The per-vector M2 above is a strawman: it drops the cross-vector covariance
terms.  For a FIXED dual-vector set W = {v_1..v_N} and target e drawn from
the error distribution, the score S = sum_i cos(2*pi*<v_i, e>/q) has EXACT
variance (over e)

    Var(S) = sum_i Var_i  +  sum_{i != j} Cov_ij,
    Var_i  = 1/2 + mu(2 v_i)/2 - mu(v_i)^2,
    Cov_ij = ( mu(v_i + v_j) + mu(v_i - v_j) ) / 2  -  mu(v_i) mu(v_j),

where mu(v) = E[cos(2*pi*<v, e>/q)] over the error distribution.  This is
the structure exploited by:

  * Ducas–Pulles, "Does the Dual-Sieve Attack on LWE even Work?"
    (ePrint 2023/302), Sec. 4/Appendix A: the Independence Heuristic fails
    because cross terms cannot be neglected; and "Accurate Score Prediction
    for Dual-Sieve Attacks" (ePrint 2023/1850), Sec. 3: with the db modeled
    as i.i.d. uniform in a ball (their Heuristic 2), Corollary 1 gives
    E[f_u] = xi(n/2, |u| r) and V[f_u] = 1/2 + xi(n/2, 2|u| r)/2
             - xi(n/2, |u| r)^2
    with xi(a, x) = Gamma(a+1) J_a(2 pi x) / (pi x)^a = 0F1(; a+1; -pi^2 x^2);
    their Heuristic 3 then identifies the fixed-db/target-random variance
    with this i.i.d.-db variance.  We implement BOTH readings:
      - "literal" (i.i.d.-db): variance over the db randomness, which for
        i.i.d. db vectors equals the per-vector sum (no cross terms) --
        this is what their V_S(rp) formula literally computes;
      - "joint" (fixed-db / random-target): the variance over targets for
        the FIXED db, which contains the pairwise cross terms above (their
        Heuristic 3 justification transfers the i.i.d.-db variance to the
        target-random distribution; for a fixed db the transfer is exact
        only when the cross terms are included).

  * Li–Zheng, "Unified Dual Attack Analyses: Covariance-Based Score
    Distribution Prediction for LWE" (ePrint 2026/1048), Lemma 6 + Thm 1:
    closed-form model with rho(t) = exp(-2 pi^2 sigma_e^2 t^2 / q^2),
    per-vector variance 1/2 - rho(||w||)^2/2 + rho(||w||)^4/2, and the
    pairwise covariance summed in closed form under their Assumption 4
    (cos of the angle between distinct sieve vectors ~ N(0, 1/beta_sieve)):
      V[F_W] ~= sum_w [1/2 - rho(||w||)^2/2 + rho(||w||)^4/2]
                + |W|(|W|-1) rho(l)^2 (exp(2 Delta^2 l^4 / beta_sieve) - 1),
    Delta = -2 pi^2 sigma_e^2 / q^2, l = the common expected vector length.
    Their sigma_theta^2 = 1/beta_sieve is justified for beta_sieve >= 36.

For the rounded (discrete) Gaussian error used in our experiments, mu(v) is
computed EXACTLY as a product of per-coordinate characteristic values
mu(v) = Re prod_j phi(v_j / q), phi from char_function below; for pairs
v_i +- v_j the exact product does not factor, so we evaluate the pair terms
under the continuous-Gaussian reading mu(v) ~= exp(-c ||v||^2) with
c = 2 pi^2 sigma^2 / q^2 (the two readings below), and validate that
reading against the exact single-vector mu on each db (reported as
max |log mu_exact - log mu_gauss|).

The pairwise sum is O(N^2); it is computed in blocks from the Gram matrix.
"""
from __future__ import annotations

import numpy as np


def char_function(t, sigma: float):
    """E[exp(2*pi*i*t*X)] for X ~ rounded Gaussian round(sigma * Z).

    t: scalar or array.  Computed by summing the probability masses
    P(X = k) over the integer lattice (truncated at 12 sigma, far
    beyond double precision for the parameters used here).
    """
    t = np.atleast_1d(np.asarray(t, dtype=np.float64).ravel())
    from scipy.stats import norm

    K = int(np.ceil(12.0 * max(sigma, 1.0))) + 10
    edges = np.arange(-K - 0.5, K + 1.5) / sigma
    cdf_vals = norm.cdf(edges)
    masses = np.diff(cdf_vals)  # P(X = k), k = -K .. K
    ks = np.arange(-K, K + 1)
    # E[exp(2 pi i t X)] = sum_k P(X=k) exp(2 pi i t k)
    # chunked vectorised evaluation (no python loop over t)
    out = np.empty(len(t), dtype=np.complex128)
    chunk = max(1, 4_000_000 // len(ks))
    for i0 in range(0, len(t), chunk):
        t_c = t[i0:i0 + chunk]
        arg = 2.0 * np.pi * np.outer(t_c, ks)
        out[i0:i0 + chunk] = (np.exp(1j * arg) * masses[None, :]).sum(axis=1)
    return out


def predicted_cdf_params(vectors, sigma: float, q: float, model: str) -> dict:
    """Predicted (mean, std) of the score S = sum_i cos(2*pi*<v_i, e>/q).

    model="M1": independence heuristic (variance N/2).
    model="M2": Ducas–Pulles corrected model (exact second moments).

    Returns dict(mean=..., std=..., var=..., model=...).
    """
    V = np.asarray(vectors, dtype=np.float64)
    if V.ndim == 1:
        V = V[None, :]
    N = V.shape[0]

    # First moments: E[cos(2*pi*<v_i, e>/q)] = Re prod_j phi(v_ij / q)
    # char_function is elementwise per entry of the flattened frequency
    # array: reshape to (N, dim) and multiply over coordinates.
    phi_mat = char_function((V / q).ravel(), sigma).reshape(V.shape)
    mu_per_vec = np.prod(phi_mat, axis=1).real

    if model == "M1":
        var = float(N) / 2.0
        return {"mean": float(mu_per_vec.sum()), "std": float(np.sqrt(var)),
                "var": var, "model": "M1"}

    if model == "M2":
        # Exact second moment: E[cos_i^2] = 1/2 + 1/2 E[cos(4*pi*<v_i,e>/q)]
        phi_mat2 = char_function((2.0 * V / q).ravel(), sigma).reshape(V.shape)
        second = np.prod(phi_mat2, axis=1).real  # E[cos(4 pi <v,e>/q)]
        var_terms = 0.5 + 0.5 * second
        mu = np.prod(phi_mat, axis=1).real
        var = float(np.sum(var_terms - mu**2))
        return {"mean": float(mu_per_vec.sum()), "std": float(np.sqrt(max(var, 0.0))),
                "var": var, "model": "M2"}

    raise ValueError(f"unknown model {model!r}")


# ---------------------------------------------------------------------------
# Exact per-coordinate characteristic table for the rounded Gaussian
# ---------------------------------------------------------------------------

_CHAR_TABLE_CACHE: dict = {}


def char_table(q: int, sigma: float) -> np.ndarray:
    """phi_tab[k] = E[exp(2*pi*i*k*X/q)], X ~ round(sigma * Z), k = 0..q-1.

    Exact for the rounded (discrete) Gaussian error used in all experiments
    (the error enters the score only through <v, e> mod q, and cos is 1-periodic
    in the normalised argument, so per-coordinate values only depend on the
    residue k = v_j mod q).
    """
    key = (int(q), float(sigma))
    if key in _CHAR_TABLE_CACHE:
        return _CHAR_TABLE_CACHE[key]
    ks = np.arange(q, dtype=np.float64)
    phi = char_function(ks / q, sigma)
    _CHAR_TABLE_CACHE[key] = phi
    return phi


def mu_exact_table(V: np.ndarray, q: int, sigma: float) -> np.ndarray:
    """Exact mu(v_i) = Re prod_j phi((v_ij mod q)/q) for every row of V."""
    V = np.asarray(V, dtype=np.int64)
    phi = char_table(q, sigma)
    return np.prod(phi[V % q], axis=1).real


def mu_gauss(V: np.ndarray, sigma: float, q: float) -> np.ndarray:
    """Continuous-Gaussian reading: mu(v) = exp(-c ||v||^2), c = 2 pi^2 sigma^2/q^2.

    This is rho(||v||) of Li-Zheng (2026/1048, Lemma 6) and the small-argument
    limit of the Ducas-Pulles xi function (2023/1850, Remark 1:
    xi(a, x) ~ exp(-pi^2 x^2/(a+1)) with a = n/2 matches to O(1/n)).
    """
    V = np.asarray(V, dtype=np.float64)
    c = 2.0 * np.pi**2 * sigma**2 / float(q) ** 2
    return np.exp(-c * np.sum(V * V, axis=1))


def _log_cosh_minus1(t: np.ndarray) -> np.ndarray:
    """Stable log(cosh(t) - 1); t = 0 maps to -inf (term contributes 0)."""
    out = np.empty_like(t)
    small = np.abs(t) < 20.0
    with np.errstate(divide="ignore"):
        ts = t[small]
        # cosh(t)-1 = 2 sinh^2(t/2); log = log(2) + 2*log(sinh(t/2))
        out[small] = np.log(2.0) + 2.0 * np.log(np.sinh(np.abs(ts) / 2.0))
    out[~small] = np.abs(t[~small]) - np.log(2.0)
    return out


def predicted_joint_variance(vectors, sigma: float, q: float,
                             mode: str = "gauss",
                             pair_block: int = 1024,
                             validate_subsample: int | None = None) -> dict:
    """M3: fixed-db joint variance prediction with pairwise cross terms.

    Var(S) = sum_i [1/2 + mu(2 v_i)/2 - mu(v_i)^2]
           + sum_{i != j} [ (mu(v_i+v_j) + mu(v_i-v_j))/2 - mu(v_i) mu(v_j) ]
             = sum_i [1/2 + mu(2 v_i)/2 - mu(v_i)^2]
             + 2 * sum_{i < j} exp(-c (r_i^2 + r_j^2)) (cosh(2 c <v_i, v_j>) - 1)

    (second line under the continuous-Gaussian reading mu(v)=exp(-c||v||^2),
    using ||v_i +- v_j||^2 = r_i^2 + r_j^2 +- 2<v_i, v_j> and
    cosh(x/2)... via the product-to-sum identity; see module docstring and
    Li-Zheng 2026/1048 Eq. (5)).

    mode="gauss": all mu via the continuous-Gaussian reading (fast, exact
                  arithmetic given that reading).
    mode="exact": per-vector terms via the exact rounded-Gaussian table;
                  pair terms via the continuous-Gaussian reading (the exact
                  pair product does not factor); if validate_subsample is
                  given, ALSO evaluate the exact pair expression
                  mu(v_i+v_j) = Re prod_j phi((v_il+v_jl) mod q / q) on a
                  random subsample of pairs and report the max log-deviation
                  from the Gaussian reading.

    Returns dict(var=..., var_diagonal=..., var_cross=..., ...).
    """
    V = np.asarray(vectors, dtype=np.float64)
    if V.ndim == 1:
        V = V[None, :]
    N = V.shape[0]
    c = 2.0 * np.pi**2 * sigma**2 / float(q) ** 2

    if mode == "exact":
        mu = mu_exact_table(V.astype(np.int64), int(q), sigma)
        mu2 = mu_exact_table((2 * V).astype(np.int64), int(q), sigma)
    elif mode == "gauss":
        mu = mu_gauss(V, sigma, q)
        mu2 = mu_gauss(2.0 * V, sigma, q)
    else:
        raise ValueError(f"unknown mode {mode!r}")

    var_diag = float(np.sum(0.5 + 0.5 * mu2 - mu**2))

    r2 = np.sum(V * V, axis=1)
    # pair contribution over ALL ordered pairs (i, j), i != j: each block row
    # i computes G[i, :] against every j, so summing over all blocks covers
    # each ordered pair exactly once (the full matrix is swept).
    cross = 0.0
    n_pairs = 0
    for i0 in range(0, N, pair_block):
        Vi = V[i0:i0 + pair_block]
        ri = r2[i0:i0 + pair_block]
        G = Vi @ V.T  # (b, N)
        base = -c * (ri[:, None] + r2[None, :])
        with np.errstate(over="ignore"):
            term = np.exp(base + _log_cosh_minus1(2.0 * c * G))
        # exclude i == j (diagonal), which is not a cross term
        for k in range(Vi.shape[0]):
            term[k, i0 + k] = 0.0
        cross += float(term.sum())
        n_pairs += term.size

    out = {
        "var": var_diag + cross,
        "var_diagonal": var_diag,
        "var_cross": cross,
        "c": c,
        "mode": mode,
        "n_pairs_evaluated": int(n_pairs),
    }

    if validate_subsample:
        # exact pair check on a random subsample: compare
        # mu_exact(v_i+v_j) + mu_exact(v_i-v_j) vs the Gaussian reading
        rng = np.random.default_rng(12345)
        Vi = rng.integers(0, N, size=validate_subsample)
        Vj = rng.integers(0, N, size=validate_subsample)
        ok = Vi != Vj
        Vi, Vj = Vi[ok], Vj[ok]
        Vs = V[Vi] + V[Vj]
        Vd = V[Vi] - V[Vj]
        mu_s_ex = mu_exact_table(Vs.astype(np.int64), int(q), sigma)
        mu_d_ex = mu_exact_table(Vd.astype(np.int64), int(q), sigma)
        mu_s_g = mu_gauss(Vs, sigma, q)
        mu_d_g = mu_gauss(Vd, sigma, q)
        # relative log-deviations, guarded against underflow
        with np.errstate(divide="ignore", invalid="ignore"):
            dev_s = np.abs(np.log(np.maximum(mu_s_ex, 1e-300)) -
                           np.log(np.maximum(mu_s_g, 1e-300)))
            dev_d = np.abs(np.log(np.maximum(mu_d_ex, 1e-300)) -
                           np.log(np.maximum(mu_d_g, 1e-300)))
        keep = np.maximum(mu_s_ex, mu_d_ex) > 1e-280
        out["pair_check"] = {
            "n_pairs": int(len(Vi)),
            "n_pairs_in_range": int(keep.sum()),
            "max_log_dev_sum": float(np.max(dev_s[keep])) if keep.any() else None,
            "max_log_dev_diff": float(np.max(dev_d[keep])) if keep.any() else None,
        }
    return out


def predicted_lz_variance(vectors, sigma: float, q: float,
                          beta_sieve: int, ell_mode: str = "rms") -> dict:
    """M4: Li-Zheng (2026/1048) Theorem 1 closed-form variance.

    V[F_W] ~= sum_w [1/2 - rho(||w||)^2/2 + rho(||w||)^4/2]
              + |W|(|W|-1) rho(l)^2 (exp(2 Delta^2 l^4 / beta_sieve) - 1)
    with rho(t) = exp(Delta t^2), Delta = -2 pi^2 sigma_e^2/q^2,
    sigma_theta^2 = 1/beta_sieve (their Assumption 4).

    ell = "the expected length of vectors in W"; the paper is ambiguous
    between the mean of the norms and the root-mean-square; BOTH readings
    are implemented (ell_mode="mean" / "rms") per the pre-registration rule
    that ambiguous formulas are implemented in both readings and labelled.
    The per-vector part uses the ACTUAL per-vector norms (the theorem's
    first sum is over w in W); only the pairwise term uses the collapsed l.
    """
    V = np.asarray(vectors, dtype=np.float64)
    if V.ndim == 1:
        V = V[None, :]
    N = V.shape[0]
    Delta = -2.0 * np.pi**2 * sigma**2 / float(q) ** 2

    r = np.sqrt(np.sum(V * V, axis=1))
    rho_r = np.exp(Delta * r**2)
    var_diag = float(np.sum(0.5 - 0.5 * rho_r**2 + 0.5 * rho_r**4))

    if ell_mode == "mean":
        ell = float(np.mean(r))
    elif ell_mode == "rms":
        ell = float(np.sqrt(np.mean(r**2)))
    else:
        raise ValueError(f"unknown ell_mode {ell_mode!r}")

    rho_l = np.exp(Delta * ell**2)
    cross = float(N * (N - 1) * rho_l**2 *
                  (np.exp(2.0 * Delta**2 * ell**4 / beta_sieve) - 1.0))
    return {
        "var": var_diag + cross,
        "var_diagonal": var_diag,
        "var_cross": cross,
        "ell": ell,
        "ell_mode": ell_mode,
        "beta_sieve": int(beta_sieve),
        "model": f"M4-LZ(ell={ell_mode})",
    }


def predicted_h0_variance(vectors, q: float) -> dict:
    """Predicted variance of S over targets t UNIFORM in Z_q^dim, fixed db.

    Per-vector: <v_i, t> mod q uniform => E[cos] = 0, Var = 1/2 (unless
    v_i = 0 mod q, then the term is constant 1).  Cross terms vanish unless
    v_i = +-v_j (mod q) (then the two cos terms coincide, covariance 1/2)
    or more generally v_i = c * v_j for c in {-1, 1} mod q; c != +-1 makes
    (X, cX) with X uniform: E[cos X cos cX] = 0 still (orthogonality of
    distinct characters), so only the +-1 case contributes.
    """
    V = np.asarray(vectors, dtype=np.int64)
    N = V.shape[0]
    Vq = V % q
    zero = np.all(Vq == 0, axis=1)
    nz = Vq[~zero]
    # A row and its negation map to the same canonical form: normalise by the
    # sign of the first nonzero coordinate, then count duplicates via a
    # deterministic 61-bit polynomial hash.
    def key(rows):
        first_nz = np.argmax(rows != 0, axis=1)
        sgn = rows[np.arange(len(rows)), first_nz]
        sgn = np.where(sgn < 0, -1, 1)
        return (sgn[:, None] * rows) % q
    keys = key(nz)
    M = (1 << 61) - 1
    h = np.zeros(len(keys), dtype=np.uint64)
    for j in range(keys.shape[1]):
        h = (h * np.uint64(1315423911) + keys[:, j].astype(np.uint64)) % np.uint64(M)
    _, counts = np.unique(h, return_counts=True)
    pm_pairs = int(np.sum(counts * (counts - 1)))  # ordered +-equal pairs
    n_zero = int(zero.sum())
    n_eff = N - n_zero
    # variance: sum over nonzero rows of 1/2, plus for each ordered +-equal
    # pair an extra covariance of 1/2; zero rows contribute 0 variance.
    var = 0.5 * n_eff + 0.5 * pm_pairs
    return {"var": float(var), "n_zero_mod_q": n_zero,
            "n_pm_pairs": pm_pairs, "n": int(N)}
