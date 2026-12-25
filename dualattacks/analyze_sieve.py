"""dualattacks.analyze_sieve — sieve-regime verdict table.

Reads results/sieve_n*_a*.json and prints the sieve-regime table:
empirical score variance vs M1 (independence) and M2 (Ducas–Pulles)
predicted variances, ratios, and KS verdicts.
"""
from __future__ import annotations

import glob
import json
import os


def main():
    RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "results")
    rows = []
    for f in sorted(glob.glob(os.path.join(RESULT_DIR, "sieve_*.json"))):
        rows.append(json.load(open(f)))
    rows.sort(key=lambda r: (r["n"], r["alpha"], r["dist"]))
    print(f"{'n':>3} {'alpha':>6} {'secret':>7} | {'emp_var':>9} "
          f"{'M1_var':>9} {'M2_var':>9} | {'r(M1)':>6} {'r(M2)':>6} "
          f"| {'KS p M1':>8} {'KS p M2':>8} | {'ok':>4}")
    print("-" * 100)
    for r in rows:
        p1 = r["ks_M1"]["ks_p"]
        p2 = r["ks_M2"]["ks_p"]
        v1 = "M1-support" if p1 >= 0.01 else "M1-REJECT"
        v2 = "M2-support" if p2 >= 0.01 else "M2-REJECT"
        print(f"{r['n']:>3} {r['alpha']:>6} {r['dist']:>7} | "
              f"{r['empirical_var']:>9.2f} {r['pred_M1_var']:>9.2f} "
              f"{r['pred_M2_var']:>9.2f} | {r['var_ratio_M1']:>6.2f} "
              f"{r['var_ratio_M2']:>6.2f} | {p1:>8.3f} {p2:>8.3f} | "
              f"{r['n_ok']:>2}/{r['n_seeds']}  {v1}/{v2}")


if __name__ == "__main__":
    main()
