"""dualattacks.analyze_robust — F3/F6 robust statistics over the full seed pool.

For every sieve point, gathers ALL per-seed records (original seeds 1000-1009,
extension seeds 1100-1119, db-build seeds 2000-2004) and computes:

  - the empirical variance ratio r = Var(scores)/mean predicted M1 var;
  - leave-one-out and leave-two-out jackknife distributions of r
    (no chi-square CIs: circular under the dispute — see Amendment 3);
  - EXACT one-sample KS tests (scipy method='exact') of each model's
    predicted Gaussian CDF (parameters PREDICTED per seed, not fitted) against
    the pooled score distribution;
  - an analytic power analysis (F-test on the variance ratio, Gaussian
    sampling) for n = 10..50 seeds at a range of true ratios, plus the same
    power under a heavy-tailed sampling model (t with df matched to the
    strong-point kurtosis) as a robustness check.

Writes dualattacks/results/robust_stats.json and prints tables.
"""
from __future__ import annotations

import glob
import json
import os
from itertools import combinations

import numpy as np
from scipy import stats

RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def collect():
    """per-seed records grouped by (n, alpha, dist)."""
    groups = {}
    for f in sorted(glob.glob(os.path.join(RESULT_DIR, "seed_sieve_*.json"))):
        r = json.load(open(f))
        key = (r["n"], r["alpha"], r["dist"])
        groups.setdefault(key, []).append(r)
    return groups


def pooled_view(groups):
    """F4-corrected pooled view per (n, alpha).

    At the same seed the binary/cbd runs share the db and (at n=40) much
    of the error draws (§5.2 of VALIDITY.md), so:
      - n == 40: use ONLY the binary series (independent draws);
      - n >= 45: paired score correlation is ~0 (measured), pool both
        dists (unbiased; nominal error bars approximately valid).
    Exact KS against the per-seed predicted Gaussian; LOO jackknife.
    """
    by_na = {}
    for (n, a, d), rows in groups.items():
        by_na.setdefault((n, a), {}).setdefault(d, []).extend(rows)
    out = []
    for (n, a), dists in sorted(by_na.items()):
        if n == 40:
            rows = dists.get("binary", [])
            mode = "binary-only"
        else:
            rows = dists.get("binary", []) + dists.get("cbd", [])
            mode = "pooled"
        if len(rows) < 3:
            continue
        scores = np.array([r["score"] for r in rows])
        var_pred = float(np.mean([r["pred_M1"]["std"] ** 2 for r in rows]))
        mu_pred = float(np.mean([r["pred_M1"]["mean"] for r in rows]))
        jk = variance_ratio_jackknife(scores, var_pred)
        ks = exact_ks(scores, mu_pred, np.sqrt(var_pred))
        out.append({"n": n, "alpha": a, "mode": mode, "seeds": len(scores),
                    "ratio": jk["ratio"], "loo": jk["loo"], "lto": jk["lto"],
                    "ks": ks})
    return out


def variance_ratio_jackknife(scores, var_pred):
    scores = np.asarray(scores)
    n = len(scores)
    s2 = scores.var(ddof=1)
    r = s2 / var_pred
    loo = []
    for i in range(n):
        keep = np.delete(scores, i)
        loo.append(keep.var(ddof=1) / var_pred)
    lto = []
    for i, j in combinations(range(n), 2):
        keep = np.delete(scores, [i, j])
        if len(keep) >= 3:
            lto.append(keep.var(ddof=1) / var_pred)
    lto_stats = ({"median": float(np.median(lto)), "min": float(np.min(lto)),
                  "max": float(np.max(lto))} if lto else None)
    return {
        "n": n, "ratio": float(r),
        "loo": {"median": float(np.median(loo)), "min": float(np.min(loo)),
                "max": float(np.max(loo)), "values": [float(x) for x in loo]},
        "lto": lto_stats,
    }


def exact_ks(scores, mu, sd):
    """Exact one-sample KS against the fully specified predicted Gaussian."""
    res = stats.kstest(np.asarray(scores), stats.norm(mu, sd).cdf,
                       method="exact")
    return {"ks_stat": float(res.statistic), "ks_p": float(res.pvalue),
            "n": len(scores), "mode": "exact"}


def power_analytic(n: int, ratio: float, level: float = 0.05) -> float:
    """Power of the two-sided variance-ratio test, Gaussian sampling.

    H0: sigma^2 = sigma0^2 (M1 prediction).  Test statistic
    (n-1) s^2 / sigma0^2 ~ chi2_{n-1} under H0,
    (n-1) s^2 / (ratio*sigma0^2) ~ chi2_{n-1} under the alternative.
    """
    df = n - 1
    lo = stats.chi2.ppf(level / 2, df)
    hi = stats.chi2.ppf(1 - level / 2, df)
    # reject if s2/sigma0^2 outside [lo/df, hi/df]; under alternative the
    # statistic (n-1)s2/(ratio sigma0^2) ~ chi2_df, i.e. s2/sigma0^2 = X/ratio
    return float(stats.chi2.sf(hi / ratio, df) + stats.chi2.cdf(lo / ratio, df))


def power_heavytail(n: int, ratio: float, df_t: float, n_mc: int = 200_000,
                    level: float = 0.05, seed: int = 777) -> float:
    """Same test, but scores sampled from a scaled t_df (heavy tails),
    standardised so that the true variance equals ratio * sigma0^2."""
    rng = np.random.default_rng(seed)
    # t_df has variance df/(df-2); standardise to unit variance then scale
    scale = np.sqrt(ratio * (df_t - 2) / df_t)
    draws = rng.standard_t(df_t, size=(n_mc, n)) * scale
    s2 = draws.var(axis=1, ddof=1)
    df = n - 1
    lo = stats.chi2.ppf(level / 2, df)
    hi = stats.chi2.ppf(1 - level / 2, df)
    rej = (s2 > hi / df) | (s2 < lo / df)
    return float(rej.mean())


def main():
    groups = collect()
    out = {"points": [], "pooled_view": [], "power_analysis": {}}
    print(f"{'n':>3} {'alpha':>6} {'secret':>7} | {'seeds':>5} {'ratio':>7} "
          f"| LOO median [min,max] | LTO median | KS exact p")
    print("-" * 95)
    for key in sorted(groups):
        n, alpha, dist = key
        rs = groups[key]
        scores = np.array([r["score"] for r in rs])
        var_preds = np.array([r["pred_M1"]["std"] ** 2 for r in rs])
        var_pred = float(var_preds.mean())
        mu_pred = float(np.mean([r["pred_M1"]["mean"] for r in rs]))
        jk = variance_ratio_jackknife(scores, var_pred)
        ks = exact_ks(scores, mu_pred, np.sqrt(var_pred))
        row = {
            "n": n, "alpha": alpha, "dist": dist,
            "seeds": int(len(scores)), "seed_list": sorted(r["seed"] for r in rs),
            "emp_var": float(scores.var(ddof=1)), "pred_M1_var": var_pred,
            "pred_M1_mean": mu_pred,
            "jackknife": jk, "ks_exact_M1": ks,
        }
        out["points"].append(row)
        lto_s = jk["lto"]
        lto_txt = (f"{lto_s['median']:6.2f}" if lto_s else "  n/a ")
        print(f"{n:>3} {alpha:>6} {dist:>7} | {len(scores):>5} {jk['ratio']:>7.2f} "
              f"| {jk['loo']['median']:6.2f} [{jk['loo']['min']:.2f},{jk['loo']['max']:.2f}] "
              f"| {lto_txt} | {ks['ks_p']:.4f}")

    # power analysis
    for n_seeds in (10, 20, 30, 40, 50):
        row = {}
        for ratio in (1.5, 2, 3, 5, 10, 33):
            row[f"ratio_{ratio}"] = {
                "gaussian": power_analytic(n_seeds, ratio),
                "heavytail_t5": power_heavytail(n_seeds, ratio, df_t=5),
            }
        out["power_analysis"][f"n_{n_seeds}"] = row

    # F4-corrected pooled view (the primary table for VALIDITY.md)
    print("\nPooled view (n=40: binary-only; n>=45: both dists pooled):")
    print(f"{'n':>3} {'alpha':>6} {'mode':>12} | {'seeds':>5} {'ratio':>7} "
          f"| LOO median [min,max] | LTO med | KS exact p")
    pv = pooled_view(groups)
    out["pooled_view"] = pv
    for r in pv:
        lto_s = r["lto"]
        lto_txt = (f"{lto_s['median']:7.2f}" if lto_s else "    n/a")
        print(f"{r['n']:>3} {r['alpha']:>6} {r['mode']:>12} | {r['seeds']:>5} "
              f"{r['ratio']:>7.3f} | {r['loo']['median']:6.2f} "
              f"[{r['loo']['min']:.2f},{r['loo']['max']:.2f}] | {lto_txt} | {r['ks']['ks_p']:.4f}")
    print("\nPower (two-sided level 0.05 variance-ratio test):")
    print(f"{'seeds':>6} | " + " | ".join(f"r={r:>4}" for r in (1.5, 2, 3, 5, 10, 33)))
    for n_seeds in (10, 20, 30, 40, 50):
        row = out["power_analysis"][f"n_{n_seeds}"]
        cells = " | ".join(
            f"{row[f'ratio_{r}']['gaussian']:.2f}/{row[f'ratio_{r}']['heavytail_t5']:.2f}"
            for r in (1.5, 2, 3, 5, 10, 33))
        print(f"{n_seeds:>6} | {cells}")
    print("(cells: gaussian / heavy-tail t5)")

    with open(os.path.join(RESULT_DIR, "robust_stats.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("\nwrote", os.path.join(RESULT_DIR, "robust_stats.json"))


if __name__ == "__main__":
    main()
