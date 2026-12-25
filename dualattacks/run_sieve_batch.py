"""dualattacks.run_sieve_batch — run a bounded batch of sieve-grid seeds.

Designed to be invoked synchronously (e.g. from a scheduled loop): it
runs the next INCOMPLETE seeds of the sieve-regime grid until either
~12 seeds are done or ~8 minutes elapse, then exits.  Resumable: seeds
with existing valid records are skipped.

A "seed" here = one (n, alpha, dist, seed) experiment: kernel lattice
basis, BKZ-20 reduction, g6k bgj1 sieve (dim 56), score over the db.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable

NS = [40, 50, 60, 70]
ALPHAS = [0.005, 0.01]
DISTS = ["binary", "cbd"]
SEEDS = list(range(1000, 1010))  # 10 seeds per point (amended minimum)

BUDGET_SEC = 480
BATCH = 12
PAR = 4


def incomplete_jobs():
    jobs = []
    for n in NS:
        for alpha in ALPHAS:
            for dist in DISTS:
                for seed in SEEDS:
                    tag = f"n{n}_a{alpha}_{dist}_s{seed}"
                    out = os.path.join(RESULT_DIR, f"seed_sieve_{tag}.json")
                    ok = False
                    if os.path.exists(out):
                        try:
                            rec = json.load(open(out))
                            ok = (rec.get("score") is not None
                                  and rec.get("db_size", 0) > 0)
                        except Exception:
                            ok = False
                    if not ok:
                        jobs.append((n, alpha, dist, seed))
    return jobs


def run_job(job):
    n, alpha, dist, seed = job
    tag = f"n{n}_a{alpha}_{dist}_s{seed}"
    out = os.path.join(RESULT_DIR, f"seed_sieve_{tag}.json")
    cmd = [PY, "-m", "dualattacks.run_seed_sieve",
           "--n", str(n), "--alpha", str(alpha), "--dist", dist,
           "--seed", str(seed), "--out", out]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=2400, cwd=REPO,
                           start_new_session=True)
    except subprocess.TimeoutExpired:
        return job, False, "timeout"
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()[-1:] or ["(none)"]
        return job, False, f"exit {r.returncode}: {tail[0][:160]}"
    return job, True, None


def main():
    t_start = time.time()
    jobs = incomplete_jobs()
    if not jobs:
        print("ALL SEEDS COMPLETE")
        return
    # bounded batch
    batch = jobs[:max(BATCH, PAR)]
    print(f"{len(jobs)} seeds remaining; running {len(batch)} "
          f"({PAR} parallel)", flush=True)
    from multiprocessing import Pool
    fails = 0
    with Pool(PAR) as pool:
        for (job, ok, err) in pool.imap_unordered(run_job, batch):
            n, alpha, dist, seed = job
            if ok:
                print(f"ok   n={n} a={alpha} {dist} seed={seed}", flush=True)
            else:
                fails += 1
                print(f"FAIL n={n} a={alpha} {dist} seed={seed}: {err}",
                      flush=True)
            if time.time() - t_start > BUDGET_SEC:
                break
    remaining = len(incomplete_jobs())
    print(f"batch done: {remaining} seeds remaining, {fails} failures "
          f"in this batch", flush=True)
    if fails > 0 and remaining == fails:
        print("WARNING: all remaining seeds fail; check logs", flush=True)


if __name__ == "__main__":
    main()
