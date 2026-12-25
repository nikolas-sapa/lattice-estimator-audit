"""dualattacks.finish_grid — parallel completion of the grid records.

Runs the missing seeds of each grid_*.json point in parallel
(multiprocessing pool; 12 workers on this machine), recomputes the KS
tests, and rewrites the records.
"""
from __future__ import annotations

import glob
import json
import os
from multiprocessing import Pool

from dualattacks.run_grid import run_seed_subprocess, RESULT_DIR
from dualattacks.ks import ks_test_predicted, gaussian_cdf


def _run_seed_task(args):
    n, alpha, dist, seed = args
    try:
        rec, err = run_seed_subprocess(n, alpha, dist, seed,
                                       outdir=RESULT_DIR)
        if err is not None:
            # fallback: bounded-tour path (single core per seed)
            rec, err2 = run_seed_subprocess(n, alpha, dist, seed,
                                            float_type="dpe")
            if err2 is not None:
                return seed, None, err2
        return seed, rec, None
    except Exception as ex:  # never let one seed kill the pool
        return seed, None, f"{type(ex).__name__}: {ex}"


def finish_point(path: str, workers: int = 12) -> dict:
    rec = json.load(open(path))
    # which seeds are still missing?
    have = {r["seed"] for r in rec["seed_scores"]}
    all_seeds = [1000 + k for k in range(20)]
    missing = [s for s in all_seeds if s not in have]
    if missing:
        print(f"n={rec['n']} a={rec['alpha']} {rec['dist']}: "
              f"{len(missing)} missing seeds", flush=True)
        with Pool(min(workers, len(missing))) as pool:
            results = pool.map(_run_seed_task, [(rec["n"], rec["alpha"],
                                                 rec["dist"], s)
                                                for s in missing])
        ok = 0
        for seed, r, err in results:
            if err is not None:
                print(f"  STILL FAILING seed {seed}: {err}", flush=True)
                continue
            rec["seed_scores"].append({
                "seed": r["seed"], "score": r["score"],
                "pred_M1_mean": r["pred_M1"]["mean"],
                "pred_M1_std": r["pred_M1"]["std"],
                "pred_M2_mean": r["pred_M2"]["mean"],
                "pred_M2_std": r["pred_M2"]["std"],
                "min_norm": r["min_norm"],
            })
            ok += 1
        print(f"  recovered {ok}/{len(missing)}", flush=True)
    else:
        # recompute KS anyway to normalise the record
        pass

    zvals_M1 = [(r["score"] - r["pred_M1_mean"]) / r["pred_M1_std"]
                for r in rec["seed_scores"]]
    zvals_M2 = [(r["score"] - r["pred_M2_mean"]) / r["pred_M2_std"]
                for r in rec["seed_scores"]]
    rec["ks_M1"] = ks_test_predicted(zvals_M1, gaussian_cdf(0.0, 1.0))
    rec["ks_M2"] = ks_test_predicted(zvals_M2, gaussian_cdf(0.0, 1.0))
    rec["n_ok"] = len(rec["seed_scores"])
    with open(path, "w") as f:
        json.dump(rec, f, indent=1)
    return rec


def main():
    paths = sorted(glob.glob(os.path.join(RESULT_DIR, "grid_*.json")))
    for path in paths:
        finish_point(path)


if __name__ == "__main__":
    main()
