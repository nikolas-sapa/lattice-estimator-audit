"""dualattacks.analyze — summarise grid results into the VALIDITY.md table.

Reads results/grid_*.json records and prints/writes the per-point
verdict table.  Verdict rule (pre-registered): a model is "supported"
at a point when its KS p-value >= 0.01 (not rejected); the headline
comparison reports M1-only / M2-only / both / neither support.
"""
from __future__ import annotations

import glob
import json
import os


def collect(results_dir: str):
    rows = []
    for f in sorted(glob.glob(os.path.join(results_dir, "grid_*.json"))):
        rec = json.load(open(f))
        rows.append(rec)
    return rows


def main(results_dir=None):
    import sys
    results_dir = results_dir or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "results")
    rows = collect(results_dir)
    print(f"{'n':>4} {'alpha':>6} {'secret':>8} | {'M1 KS p':>8} {'M2 KS p':>8} "
          f"| verdict")
    print("-" * 60)
    for rec in sorted(rows, key=lambda r: (r["n"], r["alpha"], r["dist"])):
        p1 = rec["ks_M1"]["ks_p"]
        p2 = rec["ks_M2"]["ks_p"]
        v1 = p1 >= 0.01
        v2 = p2 >= 0.01
        if v1 and v2:
            verdict = "both"
        elif v1:
            verdict = "M1-only"
        elif v2:
            verdict = "M2-only"
        else:
            verdict = "neither"
        print(f"{rec['n']:>4} {rec['alpha']:>6} {rec['dist']:>8} | "
              f"{p1:>8.3f} {p2:>8.3f} | {verdict}")


if __name__ == "__main__":
    main()
