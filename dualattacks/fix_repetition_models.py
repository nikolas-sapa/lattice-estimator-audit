"""dualattacks.fix_repetition_models — post-hoc correction of the model
columns in repetition_*.json.

The original run stored everything needed (p_hat, pred_mean_block,
pred_var_M1/M3/M4, h1_var) but computed the model success probabilities
with the WRONG competitor variance (it gave the H0 side the same
inflated sd as the H1 side).  The H0 side has NO cross terms (measured:
within-db H0 variance = N/2, VALIDITY.md §4), so the correct comparison
is X ~ N(pred_mean, sd_model) vs Y_i ~ N(0, sqrt(m/2)).

p_hat is model-independent and unchanged.  This script recomputes
p_M1/p_M3/p_M4, the ratios and the repetition counts from the stored
predictions, and rewrites the JSONs in place with a note.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np

from dualattacks.run_repetition import gauss_success_mc

RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def reps_needed(p, target=0.99):
    if p <= 0:
        return None
    if p >= target:
        return 1
    return int(math.ceil(math.log(1 - target) / math.log(1 - p)))


def fix(path):
    with open(path) as f:
        d = json.load(f)
    for r in d["results_per_db"]:
        for blk in r["blocks"]:
            sd_y = math.sqrt(blk["pred_var_M1"])
            for tc, cell in blk["t_cands"].items():
                tc = int(tc)
                cell["p_M1"] = gauss_success_mc(blk["pred_mean_block"],
                                                math.sqrt(blk["pred_var_M1"]),
                                                sd_y, tc)
                cell["p_M3"] = gauss_success_mc(blk["pred_mean_block"],
                                                math.sqrt(blk["pred_var_M3"]),
                                                sd_y, tc)
                cell["p_M4"] = gauss_success_mc(blk["pred_mean_block"],
                                                math.sqrt(blk["pred_var_M4"]),
                                                sd_y, tc)
                cell["ratio_hat_over_M1"] = (cell["p_hat"] / cell["p_M1"]
                                             if cell["p_M1"] > 0 else None)
                cell["reps_hat"] = reps_needed(cell["p_hat"])
                cell["reps_M1"] = reps_needed(cell["p_M1"])
                cell["reps_M3"] = reps_needed(cell["p_M3"])
    # aggregate medians
    for key, per_tc in d["aggregate"]["per_block_median"].items():
        m = int(key)
        for tc in per_tc:
            vals = {"p_hat": [], "p_M1": [], "p_M3": [], "p_M4": []}
            for r in d["results_per_db"]:
                blk = next(b for b in r["blocks"] if b["m"] == m)
                cell = blk["t_cands"][str(tc)]
                for k in vals:
                    vals[k].append(cell[k])
            per_tc[tc] = {k: float(np.median(v)) for k, v in vals.items()}
    d["note"] = ("model columns (p_M1/p_M3/p_M4, ratios, rep counts) "
                 "recomputed post-hoc with the corrected competitor "
                 "variance (H0 side = m/2, no cross terms); p_hat and all "
                 "stored predictions unchanged")
    with open(path, "w") as f:
        json.dump(d, f, indent=1)
    print("fixed", path)
    print(json.dumps(d["aggregate"]["per_block_median"], indent=1))


if __name__ == "__main__":
    import sys
    for name in sys.argv[1:] or ["repetition_strong.json", "repetition_weak.json"]:
        p = os.path.join(RESULT_DIR, name)
        if os.path.exists(p):
            fix(p)
