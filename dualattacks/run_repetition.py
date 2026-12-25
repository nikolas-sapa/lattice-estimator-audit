"""dualattacks.run_repetition — repetition-regime success-probability test (F5).

The strong point of the original grid (n=40, alpha=0.005) has a huge per-db
advantage (z ~ 4 per single score) — NOT the regime dual attacks operate in.
Real dual attacks have a tiny per-projection advantage and compensate with
many repetitions / candidates.  This experiment tests the estimator-style
success-probability model in THAT regime:

Setup per (fixed) sieve db:
  - H1 side: R repetitions; repetition r uses a random subset S_r of the db
    (|S_r| = m, the per-projection vector budget) and a FRESH LWE instance
    (fresh (s, e)); its score is S_1^(r) = sum_{i in S_r} cos(2 pi <v_i, e_r>/q).
  - H0 side: for the same subset, T_cand competitor scores from uniform
    random targets (the candidates the attack must beat; resampled per
    repetition from a precomputed pool of n_h0 uniform-target scores of the
    same subset — documented approximation).
  - Per-shot success: 1[S_1^(r) > max of the T_cand competitor scores].
  - Empirical per-shot success probability p_hat over repetitions.
  - Model predictions for the same quantity:
      * M1 (estimator default / independence): X ~ N(mu_block, m/2),
        competitors Y_i ~ N(0, m/2); p_M1 by exact simulation of the Gaussian
        model (10^6 draws, fixed seed).  mu_block = sum of predicted
        per-vector means over the ACTUAL subset vectors.
      * M3 (joint covariance model): same but X ~ N(mu_block, sd_block)
        with sd_block^2 = predicted_joint_variance of the subset (exact
        pairwise cross terms, O(m^2)).
      * M4 (Li-Zheng closed form) on the subset.
  - Repetition amplification: with k independent repetitions the estimator
    models success as 1-(1-p)^k (prob_amplify).  We report the rep count
    k needed for target success 0.99 under each model and under p_hat:
      k_hat vs k_M1 vs k_M3 — the estimator-relevant distortion factor.

Block sizes: m in {128, 512, 2048} plus the full db (m = N) as reference.
Points: strong (n=40, alpha=0.005, binary) and weak (n=40, alpha=0.01,
binary); all dbs saved by run_sieve_dbbuild.sh.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from dualattacks.predictions import (
    mu_exact_table,
    predicted_joint_variance,
    predicted_lz_variance,
)
from dualattacks.reduction import gen_instance
from dualattacks.scoring import randomized_scores


def gauss_success_mc(mu: float, sd_x: float, sd_y: float, n_cand: int,
                     n_mc: int = 200_000, seed: int = 12345) -> float:
    """P[X > max(Y_1..Y_{n_cand})], X ~ N(mu, sd_x^2), Y_i ~ N(0, sd_y^2).

    Monte-Carlo over the Gaussian model (the estimator's assumed shapes).
    NOTE: the competitor side keeps the H0 variance sd_y^2 = m/2 (no cross
    terms for uniform targets — measured and confirmed, VALIDITY.md §4);
    only the correct-guess side's variance is model-dependent.
    """
    rng = np.random.default_rng(seed)
    X = rng.normal(mu, sd_x, size=n_mc)
    Y = rng.normal(0.0, sd_y, size=(n_mc, n_cand)).max(axis=1)
    return float((X > Y).mean())


def process_db(db_path: str, n: int, alpha: float, dist: str, q: int = 3329,
               blocks=(128, 512, 2048), n_reps: int = 1000,
               n_h0: int = 4000, t_cands=(1, 16, 256), base_seed: int = 0) -> dict:
    Vd = np.load(db_path)
    V = Vd["V"]
    N, dim = V.shape
    sigma = alpha * q
    rng = np.random.default_rng(9_000_001 + 7919 * base_seed)

    # precompute H0 score pool over the full db: Z0 (n_h0, N) -> C0 (N, n_h0)
    T_unif = rng.integers(0, q, size=(n_h0, dim))
    Z0 = T_unif @ V.T  # (n_h0, N) float64
    C0 = np.cos(2.0 * np.pi * Z0 / q).T  # (N, n_h0): per-vector cos terms

    out_blocks = []
    for m in list(blocks) + [N]:
        m_eff = min(m, N)
        sub_rng = np.random.default_rng(9_000_002 + 7919 * base_seed + m)
        subsets = [sub_rng.choice(N, size=m_eff, replace=False)
                   for _ in range(n_reps)]

        h1_scores = np.empty(n_reps)
        h0_max = {tc: np.empty(n_reps) for tc in t_cands}
        # for m == N the subset is the whole db: its H0 score sum is the
        # same for every repetition -- compute once (avoid copying the
        # (N, n_h0) array per repetition)
        full_h0 = C0.sum(axis=0) if m_eff >= N else None
        for r, idx in enumerate(subsets):
            _, s, e, b = gen_instance(n, q, sigma,
                                      seed=9_000_003 + 104_729 * (base_seed * 1000 + r),
                                      dist=dist)
            z = V[idx] @ e.astype(np.float64)
            h1_scores[r] = np.sum(np.cos(2.0 * np.pi * z / q))
            # competitor scores of the SAME subset against the H0 pool
            sub_h0 = full_h0 if full_h0 is not None else C0[idx].sum(axis=0)
            for tc in t_cands:
                pick = sub_rng.choice(n_h0, size=min(tc, n_h0), replace=False)
                h0_max[tc][r] = sub_h0[pick].max()

        # predictions on the union of used vectors is not needed; per-repetition
        # predictions use the actual subset -- for speed, predict per unique
        # subset via aggregate sums (mu_block exact per subset).
        res_m = {"m": int(m_eff), "n_reps": int(n_reps),
                 "t_cands": {}, "h1_mean": float(h1_scores.mean()),
                 "h1_var": float(h1_scores.var(ddof=1))}

        # predicted per-block mean/variance for a sample of subsets; for
        # m == N all subsets are identical -> predict once (the O(N^2)
        # pair sweep is the bottleneck otherwise)
        n_pred_subsets = 1 if m_eff >= N else 32
        mu_sub = []
        var_sub_m3 = []
        var_sub_m1 = []
        var_sub_m4 = []
        for idx in subsets[:n_pred_subsets]:
            mu_sub.append(float(mu_exact_table(V[idx].astype(np.int64),
                                               q, sigma).sum()))
            sub = V[idx].astype(np.float64)
            var_sub_m1.append(float(len(idx)) / 2.0)
            pj = predicted_joint_variance(sub, sigma, q, mode="gauss")
            var_sub_m3.append(pj["var"])
            pl = predicted_lz_variance(sub, sigma, q, beta_sieve=56, ell_mode="rms")
            var_sub_m4.append(pl["var"])
        res_m["pred_mean_block"] = float(np.mean(mu_sub))
        res_m["pred_var_M1"] = float(np.mean(var_sub_m1))
        res_m["pred_var_M3"] = float(np.mean(var_sub_m3))
        res_m["pred_var_M4"] = float(np.mean(var_sub_m4))

        for tc in t_cands:
            succ = (h1_scores > h0_max[tc]).astype(float)
            p_hat = float(succ.mean())
            sd_y = (res_m["pred_var_M1"]) ** 0.5  # H0 side: m/2, no cross terms
            p_m1 = gauss_success_mc(res_m["pred_mean_block"],
                                    (res_m["pred_var_M1"]) ** 0.5, sd_y, tc)
            p_m3 = gauss_success_mc(res_m["pred_mean_block"],
                                    (res_m["pred_var_M3"]) ** 0.5, sd_y, tc)
            p_m4 = gauss_success_mc(res_m["pred_mean_block"],
                                    (res_m["pred_var_M4"]) ** 0.5, sd_y, tc)

            def reps_needed(p, target=0.99):
                if p <= 0:
                    return None
                if p >= target:
                    return 1
                return int(np.ceil(np.log(1 - target) / np.log(1 - p)))

            res_m["t_cands"][str(tc)] = {
                "p_hat": p_hat,
                "p_hat_binom_se": float(max(p_hat * (1 - p_hat), 1e-12) ** 0.5
                                        / n_reps),
                "p_M1": p_m1, "p_M3": p_m3, "p_M4": p_m4,
                "ratio_hat_over_M1": (p_hat / p_m1) if p_m1 > 0 else None,
                "reps_hat": reps_needed(p_hat),
                "reps_M1": reps_needed(p_m1),
                "reps_M3": reps_needed(p_m3),
            }
        out_blocks.append(res_m)
        print(f"  db {base_seed}: m={m_eff} done", flush=True)

    return {"db_path": db_path, "n": n, "alpha": alpha, "dist": dist,
            "db_size": int(N), "blocks": out_blocks}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--point", choices=["strong", "weak"], required=True)
    ap.add_argument("--n-reps", type=int, default=1000)
    ap.add_argument("--n-h0", type=int, default=4000)
    ap.add_argument("--out", type=str, required=True)
    args = ap.parse_args()

    if args.point == "strong":
        n, alpha, dist = 40, 0.005, "binary"
    else:
        n, alpha, dist = 40, 0.01, "binary"

    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    db_paths = sorted(
        os.path.join(R, "dbs", f"db_n{n}_a{alpha}_{dist}_s{s}.npz")
        for s in range(2000, 2005))
    db_paths = [p for p in db_paths if os.path.exists(p)]
    if not db_paths:
        raise SystemExit("no dbs found; run run_sieve_dbbuild.sh first")

    results = []
    for i, p in enumerate(db_paths):
        t0 = time.time()
        r = process_db(p, n, alpha, dist, n_reps=args.n_reps,
                       n_h0=args.n_h0, base_seed=i)
        r["wall_s"] = time.time() - t0
        results.append(r)
        print(f"[{i+1}/{len(db_paths)}] {p} ({r['wall_s']:.0f}s)", flush=True)

    # aggregate across dbs (medians over dbs of the per-block quantities)
    agg = {"point": args.point, "n": n, "alpha": alpha, "dist": dist,
           "n_dbs": len(results), "n_reps": args.n_reps,
           "per_block_median": {}}
    for m in results[0]["blocks"]:
        key = m["m"]
        per_tc = {}
        for tc in m["t_cands"]:
            vals = {k: [] for k in ("p_hat", "p_M1", "p_M3", "p_M4")}
            for r in results:
                blk = next(b for b in r["blocks"] if b["m"] == key)
                vals["p_hat"].append(blk["t_cands"][tc]["p_hat"])
                vals["p_M1"].append(blk["t_cands"][tc]["p_M1"])
                vals["p_M3"].append(blk["t_cands"][tc]["p_M3"])
                vals["p_M4"].append(blk["t_cands"][tc]["p_M4"])
            per_tc[tc] = {k: float(np.median(v)) for k, v in vals.items()}
        agg["per_block_median"][str(key)] = per_tc

    out = {"aggregate": agg, "results_per_db": results}
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", args.out)
    print(json.dumps(agg["per_block_median"], indent=1))


if __name__ == "__main__":
    main()
