"""dualattacks.run_sieve_grid — parallel sieve-regime experiment grid.

Amended pre-registration (dated note in PHASE-B-SPEC.md, 2026-12-25):
sieve-regime extension of the adjudication grid:
  n in {40, 50, 60, 70}; alpha in {0.005, 0.01}; secrets binary + cbd;
  q = 3329; kernel lattice (m = 4n) BKZ-20 reduced; g6k bgj1 sieve on
  the first 64 coordinates of the reduced basis; score over the full
  sieve db; 10 seeds per point (minimum allowed by the amendment).

Runs each seed in a subprocess (crash isolation) on a multiprocessing
pool of 10 workers (machine has 12 cores; kept low because of
contention from other jobs on this machine).
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

from dualattacks.run_grid import RESULT_DIR, machine_profile
from dualattacks.ks import ks_test_predicted, gaussian_cdf


def _task(args):
    n, alpha, dist, seed = args
    import subprocess
    import sys
    PY = sys.executable
    tag = f"n{n}_a{alpha}_{dist}_s{seed}"
    out = os.path.join(RESULT_DIR, f"seed_sieve_{tag}.json")
    # resume: skip if a valid record already exists
    if os.path.exists(out):
        try:
            with open(out) as f:
                rec = json.load(f)
            if rec.get("score") is not None and rec.get("db_size", 0) > 0:
                return rec, None
        except Exception:
            pass
    cmd = [PY, "-m", "dualattacks.run_seed_sieve",
           "--n", str(n), "--alpha", str(alpha), "--dist", dist,
           "--seed", str(seed), "--out", out]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600,
                           cwd=os.path.dirname(os.path.dirname(
                               os.path.abspath(__file__))))
    except subprocess.TimeoutExpired:
        return None, "timeout"
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()[-1:] or ["(none)"]
        return None, f"exit {r.returncode}: {tail[0][:160]}"
    with open(out) as f:
        return json.load(f), None


def main():
    import numpy as np

    ns = [40, 50, 60, 70]
    alphas = [0.005, 0.01]
    dists = ["binary", "cbd"]
    seeds = list(range(1000, 1010))  # 10 seeds (amended minimum)

    jobs = []
    for n in ns:
        for alpha in alphas:
            for dist in dists:
                for seed in seeds:
                    jobs.append((n, alpha, dist, seed))

    results = {}
    with Pool(6) as pool:
        for (n, alpha, dist, seed), (rec, err) in zip(jobs, pool.map(_task, jobs)):
            key = (n, alpha, dist)
            results.setdefault(key, {"recs": [], "failures": []})
            if err is not None:
                results[key]["failures"].append({"seed": seed, "error": err})
                print(f"FAIL n={n} a={alpha} {dist} seed={seed}: {err}",
                      flush=True)
            else:
                results[key]["recs"].append(rec)

    for key, data in sorted(results.items()):
        n, alpha, dist = key
        recs = data["recs"]
        if not recs:
            print(f"point n={n} a={alpha} {dist}: ALL SEEDS FAILED", flush=True)
            continue
        z1 = [(r["score"] - r["pred_M1"]["mean"]) / r["pred_M1"]["std"]
              for r in recs]
        z2 = [(r["score"] - r["pred_M2"]["mean"]) / r["pred_M2"]["std"]
              for r in recs]
        scores = np.array([r["score"] for r in recs])
        # empirical variance of the score across seeds (raw, not z-scored)
        out = {
            "n": n, "alpha": alpha, "q": 3329, "dist": dist, "m": 4 * n,
            "sieve_dim": recs[0]["sieve_dim"],
            "db_size_median": float(np.median([r["db_size"] for r in recs])),
            "n_seeds": 10, "n_ok": len(recs),
            "n_failed": len(data["failures"]), "failures": data["failures"],
            "scores": [r["score"] for r in recs],
            "empirical_var": float(np.var(scores)),
            "empirical_mean": float(np.mean(scores)),
            "pred_M1_mean": float(np.mean([r["pred_M1"]["mean"] for r in recs])),
            "pred_M1_var": float(np.mean([r["pred_M1"]["std"] for r in recs])**2),
            "pred_M2_mean": float(np.mean([r["pred_M2"]["mean"] for r in recs])),
            "pred_M2_var": float(np.mean([r["pred_M2"]["std"] for r in recs])**2),
            "var_ratio_M1": float(np.var(scores) /
                                  max(np.mean([r["pred_M1"]["std"] for r in recs])**2, 1e-30)),
            "var_ratio_M2": float(np.var(scores) /
                                  max(np.mean([r["pred_M2"]["std"] for r in recs])**2, 1e-30)),
            "ks_M1": ks_test_predicted(np.array(z1), gaussian_cdf(0.0, 1.0)),
            "ks_M2": ks_test_predicted(np.array(z2), gaussian_cdf(0.0, 1.0)),
            "per_seed": [
                {"seed": r["seed"], "score": r["score"],
                 "pred_M1_mean": r["pred_M1"]["mean"],
                 "pred_M1_std": r["pred_M1"]["std"],
                 "pred_M2_mean": r["pred_M2"]["mean"],
                 "pred_M2_std": r["pred_M2"]["std"],
                 "db_size": r["db_size"]}
                for r in recs
            ],
            "python": __import__("sys").version.split()[0],
            "machine": machine_profile(),
        }
        fname = f"sieve_n{n}_a{alpha}_{'bin' if dist=='binary' else 'cbd'}.json"
        with open(os.path.join(RESULT_DIR, fname), "w") as f:
            json.dump(out, f, indent=1)
        print(f"done n={n} a={alpha} {dist}: {len(recs)}/10 ok, "
              f"var_ratio M1={out['var_ratio_M1']:.2f} M2={out['var_ratio_M2']:.2f}",
              flush=True)


if __name__ == "__main__":
    main()
