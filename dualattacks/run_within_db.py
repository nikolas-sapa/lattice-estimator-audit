"""dualattacks.run_within_db — within-db variance decomposition (F2).

Design (fixed before running; see PHASE-B-SPEC.md amendment log):

For each of several INDEPENDENT seeds (each giving an independent sieve db
built from an independent LWE instance), hold the db FIXED and score the
distinguisher against many FRESH LWE instances (fresh (s, e), same n/alpha/q
distribution; the score depends only on e because <v, A s> = 0 mod q for
kernel vectors v).  This measures Var(S | db) directly, separated from the
between-db variation that confounds the per-seed variance of the original
grid (where each sample had a DIFFERENT db AND a different e).

Per db we record:
  - T fresh-instance scores  -> Var_within(db), mean_within(db)
  - H0 control: scores of uniform random targets (same db)
  - predictions on the ACTUAL db: M1 (N/2), M2 (per-vector exact 2nd moment),
    M3 (joint pairwise model, exact + gauss readings), M4 (Li-Zheng closed
    form, both ell readings), and the H0 prediction (N/2 +- duplicates)
Across dbs:
  - Var_between = Var_db(mean_within)  [between-db variation of the mean]
  - total variance of a fresh (db, e) draw predicted by
    E_db[Var(S|db)] + Var_db(E[S|db])  vs the pooled empirical variance.

Points: strong point (n=40, alpha=0.005, binary) and weak-bias point
(n=40, alpha=0.01, binary); 5 dbs each; T = 200 fresh instances per db;
2000 H0 targets per db.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

from dualattacks.predictions import (
    predicted_cdf_params,
    predicted_h0_variance,
    predicted_joint_variance,
    predicted_lz_variance,
)
from dualattacks.reduction import gen_instance
from dualattacks.scoring import randomized_scores


def load_db(path: str) -> np.ndarray:
    with np.load(path) as z:
        return z["V"]


def process_db(db_path: str, n: int, alpha: float, dist: str, q: int = 3329,
               n_fresh: int = 200, n_h0: int = 2000, base_seed: int = 0) -> dict:
    V = load_db(db_path).astype(np.float64)
    N, dim = V.shape
    sigma = alpha * q

    # --- fresh-instance (H1) scores: fresh (s, e) per trial; score depends
    # on e only (<v, A s> = 0 mod q), but we generate full instances for
    # fidelity of the record.
    scores_h1 = np.empty(n_fresh)
    norms = np.empty(n_fresh)
    for t in range(n_fresh):
        _, s, e, b = gen_instance(n, q, sigma, seed=1_000_003 * base_seed + 7919 * t,
                                  dist=dist)
        scores_h1[t] = np.sum(np.cos(2.0 * np.pi * (V @ e.astype(np.float64)) / q))
        norms[t] = np.linalg.norm(e)

    # --- H0 scores: uniform random targets, same db
    rng = np.random.default_rng(1_000_003 * base_seed + 104_729)
    scores_h0 = randomized_scores(V.astype(np.int64), q, n_h0, rng)

    # --- predictions on the ACTUAL db
    p1 = predicted_cdf_params(V, sigma, q, model="M1")
    p2 = predicted_cdf_params(V, sigma, q, model="M2")
    p3g = predicted_joint_variance(V, sigma, q, mode="gauss")
    p3e = predicted_joint_variance(V, sigma, q, mode="exact",
                                   validate_subsample=200000)
    p4_rms = predicted_lz_variance(V, sigma, q, beta_sieve=56, ell_mode="rms")
    p4_mean = predicted_lz_variance(V, sigma, q, beta_sieve=56, ell_mode="mean")
    h0_pred = predicted_h0_variance(V.astype(np.int64), q)

    return {
        "db_path": db_path, "n": n, "alpha": alpha, "dist": dist,
        "q": q, "sigma": sigma, "db_size": int(N), "sieve_dim": 56,
        "scores_h1": scores_h1.tolist(),
        "scores_h0_summary": {
            "mean": float(scores_h0.mean()), "var": float(scores_h0.var()),
            "n": int(n_h0),
            "q99": float(np.quantile(scores_h0, 0.99)),
            "max": float(scores_h0.max()),
        },
        "empirical": {
            "mean_h1": float(scores_h1.mean()),
            "var_within": float(scores_h1.var(ddof=1)),
            "se_var_within": float(scores_h1.var(ddof=1) * np.sqrt(2.0 / (n_fresh - 1))),
            "mean_h0": float(scores_h0.mean()),
            "var_h0": float(scores_h0.var(ddof=1)),
        },
        "pred": {
            "M1": {"mean": p1["mean"], "var": p1["var"]},
            "M2": {"mean": p2["mean"], "var": p2["var"]},
            "M3_joint_gauss": {"var": p3g["var"], "var_diag": p3g["var_diagonal"],
                               "var_cross": p3g["var_cross"]},
            "M3_joint_exact": {"var": p3e["var"], "var_diag": p3e["var_diagonal"],
                               "var_cross": p3e["var_cross"],
                               "pair_check": p3e.get("pair_check")},
            "M4_LZ_rms": p4_rms,
            "M4_LZ_mean": p4_mean,
            "H0": h0_pred,
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--point", choices=["strong", "weak"], default=None)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--alpha", type=float, default=None)
    ap.add_argument("--dist", type=str, default="binary")
    ap.add_argument("--seeds", type=str, default="2000,2001,2002,2003,2004",
                    help="comma-separated db seeds")
    ap.add_argument("--n-fresh", type=int, default=200)
    ap.add_argument("--n-h0", type=int, default=2000)
    ap.add_argument("--out", type=str, required=True)
    args = ap.parse_args()

    if args.point == "strong":
        n, alpha, dist = 40, 0.005, "binary"
    elif args.point == "weak":
        n, alpha, dist = 40, 0.01, "binary"
    else:
        if args.n is None or args.alpha is None:
            ap.error("either --point or --n/--alpha required")
        n, alpha, dist = args.n, args.alpha, args.dist

    seeds = [int(s) for s in args.seeds.split(",")]
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    db_paths = sorted(
        os.path.join(R, "dbs", f"db_n{n}_a{alpha}_{dist}_s{s}.npz")
        for s in seeds
    )
    db_paths = [p for p in db_paths if os.path.exists(p)]
    if not db_paths:
        print("no dbs found; run run_sieve_dbbuild.sh first", file=sys.stderr)
        sys.exit(1)

    results = []
    for i, p in enumerate(db_paths):
        t0 = time.time()
        r = process_db(p, n, alpha, dist, n_fresh=args.n_fresh,
                       n_h0=args.n_h0, base_seed=i)
        r["wall_s"] = time.time() - t0
        results.append(r)
        print(f"[{i+1}/{len(db_paths)}] {p} var_within="
              f"{r['empirical']['var_within']:.0f} ({r['wall_s']:.0f}s)", flush=True)

    # ---- across-db decomposition
    vw = np.array([r["empirical"]["var_within"] for r in results])
    mh = np.array([r["empirical"]["mean_h1"] for r in results])
    vh0 = np.array([r["empirical"]["var_h0"] for r in results])

    pred_means = np.array([r["pred"]["M1"]["mean"] for r in results])
    pred_m3 = np.array([r["pred"]["M3_joint_exact"]["var"] for r in results])
    pred_m1 = np.array([r["pred"]["M1"]["var"] for r in results])

    summary = {
        "point": args.point or f"custom_n{n}_a{alpha}", "n": n, "alpha": alpha, "dist": dist,
        "n_dbs": len(results), "n_fresh_per_db": args.n_fresh,
        "n_h0_per_db": args.n_h0,
        "var_within_per_db": vw.tolist(),
        "mean_within_per_db": mh.tolist(),
        "var_h0_per_db": vh0.tolist(),
        "decomposition": {
            "E_db[var_within]": float(vw.mean()),
            "Var_db(mean_within)": float(mh.var(ddof=1)),
            "total_predicted_for_fresh_draw": float(vw.mean() + mh.var(ddof=1)),
            "pooled_empirical_reference_grid_var": None,
        },
        "predictions_mean_over_dbs": {
            "M1_var": float(pred_m1.mean()),
            "M3_joint_exact_var": float(pred_m3.mean()),
            "M1_mean": float(pred_means.mean()),
        },
        "ratios": {
            "E_var_within_over_M1": float(vw.mean() / pred_m1.mean()),
            "E_var_within_over_M3": float(vw.mean() / pred_m3.mean()),
            "Var_between_over_M1": float(mh.var(ddof=1) / pred_m1.mean()),
        },
        "results_per_db": results,
    }
    with open(args.out, "w") as f:
        json.dump(summary, f, indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
