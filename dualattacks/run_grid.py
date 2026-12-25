"""dualattacks.run_grid — pre-registered Phase B experiment grid.

Grid (pre-registered in PHASE-B-SPEC.md):
  n in {40, 50, 60, 70, 80}; q = 3329; alpha in {0.005, 0.01}
  (error e ~ round(sigma * Z) with sigma = alpha * q); secret in
  {binary, cbd}; kernel lattice of rank m = 4n; 20 seeds per point.

Per point we record:
  - per-seed: predicted score parameters for M1 (independence heuristic)
    and M2 (Ducas-Pulles corrected model), and the measured score;
  - the KS statistic / p-value of the predicted CDF against the
    empirical score distribution (the model test);
  - machine profile and versions.

Each seed runs in an isolated subprocess (crash safety: fplll can abort
unrecoverably inside BKZ; failed seeds are logged as failures, never
hidden or imputed).

A record per (n, alpha, dist) is written to results/*.json.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time

import numpy as np

from dualattacks.ks import ks_test_predicted, gaussian_cdf

RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
PY = sys.executable


def machine_profile() -> dict:
    import multiprocessing
    return {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": multiprocessing.cpu_count(),
        "python": sys.version.split()[0],
    }


def run_seed_subprocess(n, alpha, dist, seed, q=3329, block=20, outdir=None,
                        float_type="double", extra=None):
    """Run one seed in a subprocess; returns (record, error)."""
    tag = f"n{n}_a{alpha}_{dist}_s{seed}"
    out = os.path.join(outdir, f"seed_{tag}.json") if outdir else None
    cmd = [PY, "-m", "dualattacks.run_seed",
           "--n", str(n), "--alpha", str(alpha), "--dist", dist,
           "--seed", str(seed), "--q", str(q), "--block", str(block),
           "--float-type", float_type]
    if extra:
        for k, v in extra.items():
            cmd += [k, str(v)]
    if out:
        cmd += ["--out", out]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=1800, cwd=os.path.dirname(
                               os.path.dirname(os.path.abspath(__file__))))
    except subprocess.TimeoutExpired:
        return None, f"timeout after {time.time()-t0:.0f}s"
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()[-1:] or ["(no stderr)"]
        return None, f"exit {r.returncode}: {tail[0][:200]}"
    if out:
        with open(out) as f:
            return json.load(f), None
    return json.loads(r.stdout), None


def run_point(n: int, alpha: float, dist: str, q: int = 3329,
              n_seeds: int = 20, outdir: str = RESULT_DIR) -> dict:
    """Run one grid point; failed seeds are recorded, not hidden."""
    seeds = [1000 + k for k in range(n_seeds)]
    recs = []
    failures = []
    for seed in seeds:
        rec, err = run_seed_subprocess(n, alpha, dist, seed, q=q,
                                       outdir=outdir)
        if err is not None and ("babai" in err or "Aborted" in err):
            # fplll double-precision numerical abort: retry once with the
            # more robust dpe GSO (the retry is logged either way).
            rec, err2 = run_seed_subprocess(n, alpha, dist, seed, q=q,
                                            outdir=outdir,
                                            float_type="dpe")
            if err2 is not None:
                err = err + " | dpe retry: " + err2
            else:
                err = None
        if err is not None:
            failures.append({"seed": seed, "error": err})
            print(f"  FAIL seed {seed}: {err}", flush=True)
        else:
            recs.append(rec)

    zvals_M1, zvals_M2 = [], []
    for rec in recs:
        zvals_M1.append((rec["score"] - rec["pred_M1"]["mean"])
                        / rec["pred_M1"]["std"])
        zvals_M2.append((rec["score"] - rec["pred_M2"]["mean"])
                        / rec["pred_M2"]["std"])

    return {
        "n": n, "alpha": alpha, "q": q, "dist": dist, "m": 4 * n,
        "sigma": alpha * q, "n_seeds": n_seeds,
        "n_ok": len(recs), "n_failed": len(failures), "failures": failures,
        "ks_M1": ks_test_predicted(np.array(zvals_M1), gaussian_cdf(0.0, 1.0)),
        "ks_M2": ks_test_predicted(np.array(zvals_M2), gaussian_cdf(0.0, 1.0)),
        "seed_scores": [
            {"seed": r["seed"], "score": r["score"],
             "pred_M1_mean": r["pred_M1"]["mean"],
             "pred_M1_std": r["pred_M1"]["std"],
             "pred_M2_mean": r["pred_M2"]["mean"],
             "pred_M2_std": r["pred_M2"]["std"],
             "min_norm": r["min_norm"]}
            for r in recs
        ],
        "python": sys.version.split()[0],
        "machine": machine_profile(),
    }


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, nargs="*", default=[40, 50, 60, 70, 80])
    p.add_argument("--alpha", type=float, nargs="*", default=[0.005, 0.01])
    p.add_argument("--dist", type=str, nargs="*", default=["binary", "cbd"])
    p.add_argument("--seeds", type=int, default=20)
    p.add_argument("--outdir", type=str, default=RESULT_DIR)
    args = p.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    for n in args.n:
        for alpha in args.alpha:
            for dist in ["binary", "cbd"]:
                if dist not in args.dist:
                    continue
                fname = f"grid_n{n}_a{alpha}_{'bin' if dist=='binary' else 'cbd'}.json"
                fpath = os.path.join(args.outdir, fname)
                if os.path.exists(fpath):
                    print(f"skip n={n} alpha={alpha} dist={dist} (exists)",
                          flush=True)
                    continue
                t0 = time.time()
                rec = run_point(n, alpha, dist, n_seeds=args.seeds,
                                outdir=args.outdir)
                rec["runtime_sec"] = round(time.time() - t0, 2)
                with open(fpath, "w") as f:
                    json.dump(rec, f, indent=1)
                print(f"done n={n} alpha={alpha} dist={dist} "
                      f"({rec['runtime_sec']:.1f}s, "
                      f"{rec['n_ok']}/{rec['n_seeds']} ok)", flush=True)


if __name__ == "__main__":
    main()
