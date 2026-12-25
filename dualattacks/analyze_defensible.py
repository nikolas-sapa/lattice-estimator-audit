"""dualattacks.analyze_defensible — F7/F8 analysis from the existing run log.

Defines the DEFENSIBLE model set (the cost models actually cited for PQC
security claims), recomputes the best-attack spreads restricted to it for
every audited scheme, and quantifies the red_cost_model x nn_search_cost
interaction on Kyber512's dominant attack (dual_hybrid_matzov = the
estimator's default dual_hybrid path).

Defensible set (fixed before looking at the new aggregates; follows the
adversarial-review guidance):
  red_cost_model in {MATZOV, BDGL16, GJ21, Kyber}
    - MATZOV: the estimator default; basis of the MATZOV22 NIST analysis
    - BDGL16: the classical sieving-cost model; the Kyber team's verification baseline
    - GJ21:   Guo-Johansson 2021 (dual-attack line used in PQC discussion)
    - Kyber:  the Kyber round-3 submission's own cost model
  nn_search_cost: all sub-models of the Kyber/GJ21/MATZOV classes (the nn
    knob only exists there); each (base, nn) pair is a legitimate cell.
  Excluded, with reasons:
    - CheNgu12, LaaMosPol14, ABFKSW20, ABLR21, ChaLoy21: legacy / poly-space
      models not cited in current PQC deployment claims;
    - ADPS16 (both modes): core-SVP-style counting, superseded by the models
      above; reported separately as a boundary case;
    - mitm_optimization in {analytical, numerical} on dual_hybrid_ejk20:
      the path crashes (RuntimeError beta > d) — no numbers to include;
    - all other knobs (red_shape_model, opt_step, success_probability, fft,
      optimize_d, conf.max_beta): kept at defaults for the interval; their
      isolated spreads are reported from the existing log for context.

The defensible interval per scheme = [min, max] of the best-attack cost over
ALL defensible configurations: full-estimate runs under defensible
red_cost_models, plus (LWE) the nn_search_cost cells whose base class is in
the defensible set (these set the low end: the composite cell sets
red_cost_model = Base(nn=...) on the dual attack).

Reads ONLY trust/results/run_log.jsonl (append-only, untouched).
Writes dualattacks/results/defensible_sensitivity.json.
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

DEFENSIBLE_RED = ["MATZOV", "BDGL16", "GJ21", "Kyber"]
BOUNDARY_RED = ["ADPS16-classical", "ADPS16-quantum"]


def load_log():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "trust", "results", "run_log.jsonl")
    return [json.loads(l) for l in open(p)]


def best_attack(rec):
    """min successful-attack rop_log2 in a record (None if none succeeded)."""
    vals = [a["rop_log2"] for a in rec["attacks"].values()
            if a.get("rop_log2") is not None]
    return min(vals) if vals else None


def main():
    recs = load_log()
    out = {"defensible_set": {"red_cost_model": DEFENSIBLE_RED,
                              "boundary_cases": BOUNDARY_RED,
                              "excluded": ["CheNgu12", "LaaMosPol14",
                                           "ABFKSW20", "ABLR21", "ChaLoy21",
                                           "ADPS16-classical",
                                           "ADPS16-quantum"],
                              "excluded_paths": ["mitm_optimization "
                                                 "analytical/numerical "
                                                 "(dual_hybrid_ejk20 crashes)"]},
           "schemes": {}}

    schemes = sorted({r["scheme"] for r in recs})
    for sch in schemes:
        rs = [r for r in recs if r["scheme"] == sch]

        # full-estimate runs by red_cost_model (min over duplicate runs)
        full = {}
        for r in rs:
            if (r["call"].endswith(".estimate")
                    and r["knob"] == "red_cost_model" and not r["error"]):
                b = best_attack(r)
                if b is not None:
                    full[r["value"]] = min(full.get(r["value"], 1e9), b)

        # nn_search_cost cells (per-attack dual_hybrid_matzov / SIS.lattice):
        # the composite value names the base class + nn sub-model; the run's
        # best-attack value = min(that attack, the other attacks under the
        # same base from the full runs) — the other attacks do not depend on
        # nn, so their cost under the base is the full-run value.
        nn_cells = {}
        best_other = {}
        for r in rs:
            if (r["call"].endswith(".estimate")
                    and r["knob"] == "red_cost_model" and not r["error"]
                    and r["value"] in DEFENSIBLE_RED):
                vals = [a["rop_log2"] for k2, a in r["attacks"].items()
                        if k2 not in ("dual_hybrid", "dual_hybrid_matzov")
                        and a.get("rop_log2") is not None]
                if vals:
                    best_other[r["value"]] = min(
                        best_other.get(r["value"], 1e9), min(vals))
        for r in rs:
            if r["knob"] == "nn_search_cost" and not r["error"]:
                a = best_attack(r)
                if a is None:
                    continue
                base = r["value"].split("(", 1)[0]
                nn = (r["value"].split("nn='")[1].rstrip("')")
                      if "nn='" in r["value"] else "default")
                if base in DEFENSIBLE_RED:
                    val = min(a, best_other.get(base, a))
                    nn_cells[f"{base}|{nn}"] = min(
                        nn_cells.get(f"{base}|{nn}", 1e9), val)

        defensible_vals = {k: v for k, v in full.items() if k in DEFENSIBLE_RED}
        boundary_vals = {k: v for k, v in full.items() if k in BOUNDARY_RED}
        all_vals = dict(full)
        if not defensible_vals:
            continue
        lo = min(list(defensible_vals.values()) + list(nn_cells.values()))
        hi = max(list(defensible_vals.values()) + list(nn_cells.values()))
        out["schemes"][sch] = {
            "defensible_best_attack_full_estimate": defensible_vals,
            "defensible_nn_cells": nn_cells,
            "defensible_interval_log2": [lo, hi],
            "defensible_spread": hi - lo,
            "boundary_best_attack": boundary_vals,
            "all_models_best_attack": all_vals,
            "all_models_spread": (max(all_vals.values()) - min(all_vals.values())
                                  if all_vals else None),
        }

    # ---- Kyber512 interaction: red_cost_model x nn_search_cost -------------
    k512 = [r for r in recs if r["scheme"] == "Kyber512"]
    dhm = {}
    for r in k512:
        if r["call"] == "LWE.dual_matzov" and not r["error"]:
            a = r["attacks"].get("dual_hybrid_matzov")
            if a and a.get("rop_log2") is not None:
                v = r["value"]
                base = v.split("(", 1)[0]
                nn = v.split("nn='")[1].rstrip("')") if "nn='" in v else "default"
                dhm[(base, nn)] = min(dhm.get((base, nn), 1e9), a["rop_log2"])
    interaction = {
        "cells_dual_hybrid_matzov": {f"{b}|{n}": v for (b, n), v in sorted(dhm.items())},
        "best_other_attack_per_base": best_other.get  # placeholder, replaced below
    }
    # rebuild cleanly
    best_others = {}
    for r in k512:
        if (r["call"] == "LWE.estimate" and not r["error"]
                and r["knob"] == "red_cost_model" and r["value"] in DEFENSIBLE_RED):
            vals = [a["rop_log2"] for k2, a in r["attacks"].items()
                    if k2 != "dual_hybrid" and a.get("rop_log2") is not None]
            if vals:
                best_others[r["value"]] = min(best_others.get(r["value"], 1e9),
                                              min(vals))
    interaction["best_other_attack_per_base"] = best_others
    interaction["failed_cells"] = [r["value"] for r in k512
                                   if r["call"] == "LWE.dual_matzov" and r["error"]]
    joint = {}
    for (b, n), v in dhm.items():
        if b in best_others:
            joint[f"{b}|{n}"] = min(v, best_others[b])
    interaction["joint_best_attack_surface"] = joint
    if joint:
        vals = list(joint.values())
        interaction["joint_spread"] = max(vals) - min(vals)
        by_base, by_nn = defaultdict(list), defaultdict(list)
        for k2, v in joint.items():
            b, n = k2.split("|")
            by_base[b].append(v)
            by_nn[n].append(v)
        interaction["marginal_spread_base"] = {
            b: max(v) - min(v) for b, v in by_base.items()}
        interaction["marginal_spread_nn"] = {
            n: max(v) - min(v) for n, v in by_nn.items()}
        interaction["sum_of_marginal_spreads"] = (
            max(interaction["marginal_spread_base"].values() or [0])
            + max(interaction["marginal_spread_nn"].values() or [0]))
    out["Kyber512_interaction"] = interaction

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "results", "defensible_sensitivity.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", out_path)

    print(f"\n{'scheme':>16} | defensible interval | spread | all-model spread")
    for sch, d in out["schemes"].items():
        lo, hi = d["defensible_interval_log2"]
        print(f"{sch:>16} | {lo:8.1f} - {hi:8.1f} | {d['defensible_spread']:6.1f} | "
              f"{d['all_models_spread']}")
    print("\nKyber512 interaction:")
    print(json.dumps({k: v for k, v in interaction.items()
                      if k != "cells_dual_hybrid_matzov"}, indent=1))


if __name__ == "__main__":
    main()
