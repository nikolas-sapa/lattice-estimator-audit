"""dualattacks.retry_failed — re-run failed seeds of existing grid records.

For every results/grid_*.json record, re-run the seeds that failed
(with the robust dpe GSO directly), merge successes into the record,
recompute the KS tests, and rewrite the record.  Seeds that still fail
remain logged as failures.
"""
from __future__ import annotations

import glob
import json
import os

from dualattacks.run_grid import run_seed_subprocess, RESULT_DIR
import numpy as np
from dualattacks.ks import ks_test_predicted, gaussian_cdf


def fix_record(path: str):
    rec = json.load(open(path))
    if not rec.get("failures"):
        return False
    ok_seeds = {r["seed"] for r in rec["seed_scores"]}
    still_failed = []
    for f in rec["failures"]:
        seed = f["seed"]
        r, err = run_seed_subprocess(rec["n"], rec["alpha"], rec["dist"],
                                     seed, q=rec["q"], outdir=RESULT_DIR,
                                     float_type="dpe")
        if err is not None:
            # dpe path failed too: fall back to the bounded-tour BKZ
            r2, err2 = run_seed_subprocess(rec["n"], rec["alpha"],
                                           rec["dist"], seed, q=rec["q"],
                                           outdir=RESULT_DIR,
                                           float_type="double",
                                           extra={"--max-loops": 8})
            if err2 is None:
                err = None
        else:
            r2 = None
        if err is None:
            final = r2 if r2 is not None else r
            rec["seed_scores"].append({
                "seed": final["seed"], "score": final["score"],
                "pred_M1_mean": final["pred_M1"]["mean"],
                "pred_M1_std": final["pred_M1"]["std"],
                "pred_M2_mean": final["pred_M2"]["mean"],
                "pred_M2_std": final["pred_M2"]["std"],
                "min_norm": final["min_norm"],
            })
            print(f"  recovered seed {seed} for n={rec['n']} "
                  f"a={rec['alpha']} {rec['dist']}", flush=True)
        else:
            still_failed.append({"seed": seed, "error": err})
            print(f"  STILL FAILING seed {seed}: {err}", flush=True)
    rec["failures"] = still_failed
    rec["n_ok"] = len(rec["seed_scores"])
    rec["n_failed"] = len(still_failed)

    zvals_M1, zvals_M2 = [], []
    for r in rec["seed_scores"]:
        zvals_M1.append((r["score"] - r["pred_M1_mean"]) / r["pred_M1_std"])
        zvals_M2.append((r["score"] - r["pred_M2_mean"]) / r["pred_M2_std"])
    rec["ks_M1"] = ks_test_predicted(np.array(zvals_M1), gaussian_cdf(0.0, 1.0))
    rec["ks_M2"] = ks_test_predicted(np.array(zvals_M2), gaussian_cdf(0.0, 1.0))
    with open(path, "w") as f:
        json.dump(rec, f, indent=1)
    return True


def main():
    for path in sorted(glob.glob(os.path.join(RESULT_DIR, "grid_*.json"))):
        print(path, flush=True)
        fix_record(path)


if __name__ == "__main__":
    main()
