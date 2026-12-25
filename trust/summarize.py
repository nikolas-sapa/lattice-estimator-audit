"""
Aggregation + SENSITIVITY.md generation.  Every table cell is computed from
results/sensitivity_<scheme>.json (which in turn mirrors the append-only
results/run_log.jsonl) — nothing is hand-entered.

Usage:  python -m trust.summarize
"""

import json
import os

from .harness import RESULTS_DIR, aggregate, determinism_diff
from .schemes_conf import NIST_CATEGORY
from . import VERSION

# Order of schemes in the report
SCHEME_ORDER = [
    "Kyber512",
    "Kyber768",
    "Kyber1024",
    "ML-DSA-44",
    "ML-DSA-65",
    "ML-DSA-87",
    "Frodo640",
    "Frodo976",
    "Frodo1344",
    "NTRU-HRSS-701",
    "Hawk-512",
    "Hawk-1024",
]

ATTACK_ORDER = [
    "usvp",
    "bdd",
    "bdd_hybrid",
    "bdd_mitm_hybrid",
    "dual",
    "dual_hybrid",          # as reported by LWE.estimate (MATZOV FFT dual)
    "dual_hybrid_matzov",   # same attack, per-attack direct sweeps
    "dual_hybrid_ejk20",    # EspJouKha20 dual-hybrid (estimator.lwe_dual.dual_hybrid)
    "dsd",
    "lattice",
    "large_norm",
]


def f2(x):
    """Format a log2 cost with 1 decimal (e.g. 142.2); '—' for missing."""
    return f"{x:.1f}" if isinstance(x, (int, float)) else "—"


# Interpretive cost-model subsets for the headline table.  The raw min over
# ALL knob settings includes quantum-modeled (ADPS16-quantum, ChaLoy21's
# depth-width metric, dw NN submodels) and legacy/asymptotic reduction-cost
# models, which always undercut classical NIST thresholds; we therefore also
# report (i) the min over classical-modeled runs only, and (ii) the min over
# the modern gate-model family actually used in current practice
# (RC.BDGL16 / RC.Kyber / RC.GJ21 / RC.MATZOV, any nn submodel).
CLASSICAL_BASES = {
    "CheNgu12", "BDGL16", "LaaMosPol14", "ABFKSW20", "ABLR21",
    "ADPS16-classical", "Kyber", "GJ21", "MATZOV", "ChaLoy21",
}
MODERN_BASES = {"BDGL16", "Kyber", "GJ21", "MATZOV"}


def _run_base(run):
    return run["value"].split("(", 1)[0]


def _best_in_run(run):
    vals = [
        a["rop_log2"]
        for name, a in run["attacks"].items()
        if a.get("rop_log2") is not None
    ]
    return min(vals) if vals else None


def best_cost_min(doc, bases):
    """min over runs whose knob value's base model is in `bases` (quantum NN
    submodels and ADPS16-quantum excluded by construction: their base labels
    differ; dw submodels carry base Kyber/GJ21/MATZOV so filter their
    attack-level quantum entries via the rop of the classical entries only —
    handled by using the run's best cost, where quantum-only submodels such as
    list_decoding-dw are excluded by label)."""
    vals = []
    for r in doc["runs"]:
        if r["error"] or r["knob"] not in ("red_cost_model", "nn_search_cost"):
            continue
        if _run_base(r) not in bases:
            continue
        if "-dw" in r["value"] or r["value"] == "ADPS16-quantum":
            continue
        b = _best_in_run(r)
        if b is not None:
            vals.append(b)
    return min(vals) if vals else None


def scheme_table(doc):
    agg = aggregate(doc)
    cat_name, cat_bits = None, None
    for key, (c, b) in NIST_CATEGORY.items():
        if key == doc["meta"]["scheme"]:
            cat_name, cat_bits = c, b
    rows = []
    attacks = [a for a in ATTACK_ORDER if a in agg] + [
        a for a in agg if a not in ATTACK_ORDER and a != "__best_attack__"
    ]
    header = "| attack | runs | min log2 | median log2 | max log2 | spread |"
    sep = "|---|---|---|---|---|---|"
    for a in attacks:
        s = agg[a]
        rows.append(
            f"| {a} | {s['n']} | {f2(s['min'])} | {f2(s['median'])} | {f2(s['max'])} | {s['spread']:.2f} |"
        )
    b = agg["__best_attack__"]
    margin_txt = f"{f2(b['min'])} − {cat_bits:.0f} = {b['min'] - cat_bits:+.1f}" if cat_bits else "n/a"
    rows.append(f"| **best attack across all knob settings** | {b['n']} | {f2(b['min'])} | {f2(b['median'])} | {f2(b['max'])} | **{b['spread']:.2f}** |")
    if cat_bits:
        rows.append(f"| **margin to NIST {cat_name} (2^{cat_bits:.0f})** | — | {f2(b['min'] - cat_bits)} | — | {f2(b['max'] - cat_bits)} | — |")
    return "\n".join([header, sep] + rows)


# Which attack vectors each knob can influence — the knob-effect tables use
# the best cost *within the influenced set* so that e.g. red_shape_model (which
# dual attacks ignore) is not masked by dual-attack costs.
KNOB_INFLUENCE = {
    "red_cost_model": None,  # all attacks
    "red_shape_model": {"usvp", "bdd", "bdd_hybrid", "bdd_mitm_hybrid", "lattice", "large_norm", "infinity", "dsd"},
    "nn_search_cost": {"dual_hybrid", "dual_hybrid_matzov", "lattice"},
    "opt_step": {"dual_hybrid_ejk20"},
    "success_probability": {"dual", "dual_hybrid_ejk20"},
    "mitm_optimization": {"dual_hybrid_ejk20"},
    "fft": {"dual_hybrid_ejk20"},
    "optimize_d": {"primal_usvp", "usvp"},
    "conf.max_beta": None,
    "determinism": None,
}


def spread_by_knob(doc):
    """Per knob, the spread of the best cost among the attacks that knob can
    influence, across that knob's values."""
    per_knob = {}
    for r in doc["runs"]:
        if r["error"]:
            continue
        infl = KNOB_INFLUENCE.get(r["knob"])
        vals = [
            a["rop_log2"]
            for name, a in r["attacks"].items()
            if a.get("rop_log2") is not None and (infl is None or name in infl)
        ]
        if not vals:
            continue
        per_knob.setdefault(r["knob"], {})[r["value"]] = min(vals)
    lines = ["| knob | values (best influenced-attack log2) | spread |", "|---|---|---|"]
    for knob, by_val in per_knob.items():
        items = sorted(by_val.items(), key=lambda kv: kv[1])
        cells = ", ".join(f"{v}: {f2(c)}" for v, c in items)
        spread = max(by_val.values()) - min(by_val.values()) if len(by_val) > 1 else 0.0
        lines.append(f"| {knob} | {cells} | {spread:.2f} |")
    return "\n".join(lines)


def build_report(out_path=None):
    out_path = out_path or os.path.join(os.path.dirname(RESULTS_DIR), "SENSITIVITY.md")
    parts = [
        "# SENSITIVITY.md — Phase A full-knob sensitivity map (H1)",
        "",
        f"Harness version {VERSION}. Every cell below is computed from the logged runs in "
        "`trust/results/sensitivity_<scheme>.json`, each of which is mirrored entry-by-entry in the "
        "append-only `trust/results/run_log.jsonl`. No number in this document is hand-entered.",
        "",
        "Environment: estimator @ 6876cd014402e136663b93143283fae37c455ff7 (vendored, unmodified); "
        "sage-env (conda-forge sage, python 3.11) on an Apple-silicon Mac. Environment fix applied "
        "before any run: sage-env mpmath downgraded 1.4.1 → 1.3.0 to repair sage's erf/mpmath "
        "conversion (TypeError: Cannot convert gmpy2.mpz to Integer) — an environment bug, not an "
        "estimator bug; without it the SIS infinity-norm path crashes.",
        "",
    ]
    have = []
    for name in SCHEME_ORDER:
        path = os.path.join(RESULTS_DIR, f"sensitivity_{name}.json")
        if not os.path.exists(path):
            continue
        with open(path) as f:
            doc = json.load(f)
        have.append(name)
        parts.append(f"## {name}")
        parts.append("")
        parts.append(f"- Family: `{doc['meta']['family']}`; provenance: {doc['meta']['provenance']}")
        parts.append(f"- Profile: `{doc['meta']['profile']}`; runs: {doc['meta']['n_runs']} "
                     f"(errors: {doc['meta']['n_errors']}); wall time {doc['meta']['wall_time_s']} s")
        det = determinism_diff(doc)
        parts.append(
            f"- Determinism check: identical configuration re-run → "
            f"{'identical outputs (no diffs)' if not det else 'DIFFERENCES: ' + str(det)}"
        )
        parts.append("")
        parts.append(scheme_table(doc))
        parts.append("")
        parts.append("### Isolated knob effects (best-attack cost per knob value)")
        parts.append("")
        parts.append(spread_by_knob(doc))
        parts.append("")
        errors = [(r["knob"], r["value"], r["call"], r["error"]) for r in doc["runs"] if r["error"]]
        if errors:
            parts.append("### Failed runs (logged, excluded from aggregates)")
            parts.append("")
            for knob, val, call, err in errors:
                parts.append(f"- {knob}={val} [{call}]: {err}")
            parts.append("")

    parts.append("## Headline spread numbers (falsifier check for H1)")
    parts.append("")
    parts.append(
        "| scheme | runs | best-attack min (all knobs) | min (classical models) | min (modern gate-model family) | spread (bits) | NIST cat | margin of min (classical) |"
    )
    parts.append("|---|---|---|---|---|---|---|---|")
    for name in have:
        with open(os.path.join(RESULTS_DIR, f"sensitivity_{name}.json")) as f:
            doc = json.load(f)
        agg = aggregate(doc)
        cat_name, cat_bits = NIST_CATEGORY[name]
        mc = best_cost_min(doc, CLASSICAL_BASES)
        mm = best_cost_min(doc, MODERN_BASES)
        parts.append(
            f"| {name} | {doc['meta']['n_runs']} | {f2(agg['__best_attack__']['min'])} "
            f"| {f2(mc)} | {f2(mm)} | {agg['__best_attack__']['spread']:.2f} "
            f"| {cat_name} | {f2(mc - cat_bits)} |"
        )
    parts.append("")
    parts.append(
        "Reading: 'min (all knobs)' includes quantum cost models and legacy/asymptotic models; "
        "'min (classical models)' excludes ADPS16-quantum and depth-width (dw) quantum NN submodels; "
        "'min (modern gate-model family)' restricts to BDGL16/Kyber/GJ21/MATZOV — the models used in "
        "current practice. The margin column compares the classical-only minimum against the NIST "
        "category bound. The spread column is H1's object: variation induced purely by internal "
        "modeling choices at fixed scheme parameters."
    )
    parts.append("")

    parts.extend(
        [
            "## Grid sizes and reductions (honest-coverage disclosure)",
            "",
            "Three sweep profiles were used, driven by per-run wall time on this machine:",
            "",
            "- **fast** (60 runs/scheme; 40 for SIS): full grid — 11 reduction-cost models over the",
            "  all-attacks estimate, 4 shape simulators, 21 NN-submodel runs, opt_step ∈ {1,2,4,8,16},",
            "  success_probability ∈ {0.51,0.90,0.99,0.999} on dual + dual-hybrid, mitm/fft/optimize_d",
            "  grids, conf.max_beta grid, determinism pair.  Used for Kyber512, Kyber768, ML-DSA-44,",
            "  ML-DSA-65, Frodo640, Hawk-512.",
            "- **lite** (36 runs; 23 for SIS): NN submodels restricted to MATZOV base with 4 submodels,",
            "  opt_step ∈ {4,16}, success_probability ∈ {0.51,0.99}.  Used for Kyber1024, ML-DSA-87.",
            "- **tiny** (70 runs, mostly cheap per-attack calls): the 11 reduction-cost models are",
            "  swept on the per-attack calls (primal_usvp, primal_bdd, dual, dual_hybrid_matzov)",
            "  instead of 11 full all-attacks estimates; NN restricted to MATZOV × 3 submodels;",
            "  one default full estimate retained so the hybrid vectors are still recorded.  Used for",
            "  Frodo976, Frodo1344, Hawk-1024.",
            "",
            "Per-scheme profile is recorded in each results JSON (`meta.profile`) and each run record.",
            "",
            "## Knobs not exposed by the estimator API (reported, not approximated)",
        ]
    )
    parts.extend(
        [
            "",
            "The following knobs asked for in the project spec do not exist in the estimator's API. "
            "They are listed here verbatim rather than approximated:",
            "",
        ]
    )
    from .knobs import NON_EXPOSED

    for k, v in NON_EXPOSED.items():
        parts.append(f"- **{k}** — {v}")
    parts.append("")

    parts.extend(
        [
            "## Modeling caveats",
            "",
            "- **Hawk-512 / Hawk-1024** are *not* expressible in the estimator: their key security is "
            "an instance of the (Gram) lattice-isomorphism problem, and the HAWK specification "
            "(v1.1, Table 4 and Sec. 4.1) states the NTRU modulus is one, i.e. there is no q-ary "
            "instance. We estimate a clearly-labelled q-ary surrogate built from the specification's "
            "own numbers (modulus = coarsest pk-storage modulus 2^15 / 2^17, noise σ_krsec = 1.425 / "
            "1.974, see trust/schemes_conf.py for the full citation). Treat Hawk absolute costs as "
            "surrogate outputs; the knob *spread* (H1's object) is well defined regardless.",
            "- **ML-DSA-44/65/87**: the estimator models ML-DSA's unforgeability as MSIS "
            "(SISParameters, strong-unforgeable instances) per its own schemes.py, citing the "
            "Dilithium round-3 specification. ML-DSA has no LWE-structured attack surface in the "
            "estimator, so the sensitivity sweep for these schemes runs over the SIS attack suite "
            "(lattice, large_norm), which exposes fewer optimizer knobs than the LWE suite; this "
            "asymmetry is inherent to the estimator, not the harness.",
            "- The dual attacks ignore red_shape_model (hard-coded GSA internally), and "
            "early_abort_range patience/step are hard-coded; see the not-exposed list above.",
            "",
        ]
    )

    with open(out_path, "w") as f:
        f.write("\n".join(parts))
    return out_path


if __name__ == "__main__":
    print("wrote", build_report())
