"""
Sweep harness.

Architecture
------------
A *run* is one call into the estimator with a fixed knob configuration.  A
*sweep* is the set of runs for one scheme: the full all-attacks estimate
(LWE.estimate / SIS.estimate / NTRU.estimate) under the red_cost_model and
red_shape_model grids, plus per-attack calls that expose optimizer knobs
(dual_hybrid: opt_step, success_probability, mitm_optimization, fft,
nn_search_cost; primal_usvp: optimize_d), plus the global optimizer-range knob
conf.max_beta, plus a determinism check (identical configuration re-run).

Every run is appended to results/run_log.jsonl (append-only) and every sweep
writes results/sensitivity_<scheme>.json.

Determinism / seed-perturbation honesty note (also in trust.knobs.KNOBS
'determinism'): the estimator exposes no RNG, no optimizer seed and no
float-tolerance argument; all optimizers are deterministic
gradient/binary searches (util.local_minimum, util.early_abort_range) and sage
RR precision is fixed at 53 bits with no API to change it.  Multistart is
therefore *emulated* through the documented optimizer arguments opt_step,
optimize_d and success_probability, and the determinism check verifies that
identical inputs reproduce identical outputs bit-for-bit.

conf.max_beta monkeypatching: the estimator imports conf.max_beta at module
load into lwe_dual.max_beta_global and lwe_primal.max_beta_global; the sweep
sets all three for the duration of a run and restores them afterwards.  The
vendored estimator source is never modified.
"""

import hashlib
import json
import multiprocessing as mp
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "estimator"))
sys.path.insert(0, PROJ)

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
RUN_LOG = os.path.join(RESULTS_DIR, "run_log.jsonl")

# ---------------------------------------------------------------- utilities


def _f(x):
    """JSON-safe float of a sage RealNumber / Expression / int; None for +oo."""
    if x is None:
        return None
    try:
        from sage.rings.infinity import AnInfinity

        if x is AnInfinity or x == AnInfinity:
            return None
    except Exception:
        pass
    try:
        return float(x)
    except (TypeError, ValueError):
        return str(x)


def jsonify_cost(cost):
    """Convert an estimator Cost dict to a JSON-safe dict of floats.

    rop_log2 / mem_log2 are log2 of the reported values (mem may be absent or
    +oo -> None).  All remaining impersistent fields are carried through.
    """
    out = {}
    for k, v in cost.items():
        if k in ("rop", "mem", "red", "svp", "guess", "repeat"):
            try:
                out[k + "_log2"] = None if v is None else float(v.log(2))
            except Exception:
                out[k + "_log2"] = _f(v)
        elif k in ("problems", "tag"):
            if k == "tag":
                out[k] = str(v)
        else:
            fv = _f(v)
            if isinstance(fv, (int, float)):
                out[k] = fv
    return out


def _machine_meta():
    import sage.all
    import estimator

    return {
        "machine": platform.node(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "sage": sageall_version(),
        "estimator_head": estimator_git_head(),
        "estimator_path": os.path.join(PROJ, "estimator"),
    }


def sageall_version():
    try:
        from sage.env import SAGE_VERSION

        return SAGE_VERSION
    except Exception:
        return "unknown"


def estimator_git_head():
    import subprocess

    try:
        return (
            subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=os.path.join(PROJ, "estimator"),
                capture_output=True,
                text=True,
                timeout=10,
            )
            .stdout.strip()
            .split()[0]
        )
    except Exception:
        return "unknown"


def append_run_log(record):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(RUN_LOG, "a") as f:
        f.write(json.dumps(record) + "\n")


# ------------------------------------------------------------- run specs


def build_runs(scheme_name, profile="fast"):
    """Build the list of run specs for one scheme (univariate sweeps).

    Each spec: dict(knob, value_label, call, kwargs), where kwargs carries only
    JSON-safe data; model objects are reconstructed in the worker from labels.
    """
    from .schemes_conf import SCHEMES

    from . import knobs as K

    _, family, _ = SCHEMES[scheme_name]
    runs = []

    def add(knob, value_label, call, kwargs):
        runs.append(
            {
                "scheme": scheme_name,
                "family": family,
                "knob": knob,
                "value": value_label,
                "call": call,
                "kwargs": kwargs,
                "profile": profile,
            }
        )

    # red_cost_model over the full all-attacks estimate; the `tiny` profile
    # (for schemes whose dual_hybrid costs minutes per call) replaces the 11
    # full estimates with per-attack calls over the same 11 models for
    # usvp/bdd/dual/dual_hybrid_matzov — identical model coverage on the four
    # decisive vectors, at a fraction of the wall time.  Documented as a grid
    # reduction in SENSITIVITY.md.
    red_call = f"{family}.estimate"
    for label, _ in K.red_cost_models(profile):
        if profile == "tiny" and family == "LWE":
            for c in ("LWE.primal_usvp", "LWE.primal_bdd", "LWE.dual", "LWE.dual_matzov"):
                add(
                    "red_cost_model",
                    label,
                    c,
                    {"red_cost_model": label},
                )
        else:
            add("red_cost_model", label, red_call, {"red_cost_model": label})

    # red_shape_model over the full all-attacks estimate
    for label, _ in K.red_shape_models(profile):
        add("red_shape_model", label, f"{family}.estimate", {"red_shape_model": label})

    # nn_search_cost: the MATZOV FFT dual attack (estimator's "dual_hybrid")
    # for LWE, SIS.lattice for SIS (only Kyber/GJ21/MATZOV classes accept nn=)
    nn_call = "LWE.dual_matzov" if family == "LWE" else "SIS.lattice"
    if family in ("LWE", "SIS"):
        for label, _ in K.nn_grid(profile):
            add("nn_search_cost", label, nn_call, {"red_cost_model": label})

    if family == "LWE":
        # NOTE on dual-attack naming (discovered by source inspection):
        # `LWE.dual_hybrid` (and the attack `LWE.estimate` labels "dual_hybrid")
        # is `lwe_dual.matsov` — the MATZOV-FFT dual attack [MATZOV22], whose
        # only knob is red_cost_model (its optimizer ranges are hard-coded).
        # The EspJouKha20 dual-hybrid with the optimizer knobs lives at
        # `estimator.lwe_dual.dual_hybrid`; we sweep it separately as
        # "LWE.dual_hybrid_ejk20".
        for label, _ in K.opt_step_grid(profile):
            add("opt_step", label, "LWE.dual_hybrid_ejk20", {"opt_step": int(label)})
        for label, p in K.success_probability_grid(profile):
            add("success_probability", label, "LWE.dual_hybrid_ejk20", {"success_probability": p})
            add("success_probability", label, "LWE.dual", {"success_probability": p})
        for label, v in K.mitm_grid(profile):
            add("mitm_optimization", label, "LWE.dual_hybrid_ejk20", {"mitm_optimization": v})
        for label, v in K.fft_grid(profile):
            add("fft", label, "LWE.dual_hybrid_ejk20", {"fft": v})
        for label, v in K.optimize_d_grid(profile):
            add("optimize_d", label, "LWE.primal_usvp", {"optimize_d": v})
    elif family == "NTRU":
        # NTRU estimate exposes the same red_cost/red_shape grids; no dual
        # attacks exist for NTRU (ntru.py algorithms: usvp, dsd, bdd,
        # bdd_hybrid, bdd_mitm_hybrid), so the optimizer knobs below do not
        # apply.  Recorded here for the SENSITIVITY.md "not applicable" row.
        pass

    # In tiny mode the max_beta and determinism runs also use the cheap
    # per-attack path, plus one full default-config estimate to still record
    # the hybrid vectors (bdd_hybrid / bdd_mitm_hybrid).
    max_beta_call = f"{family}.estimate"
    det_call = f"{family}.estimate"
    if profile == "tiny" and family == "LWE":
        max_beta_call = "LWE.dual_matzov"
        det_call = "LWE.dual_matzov"
        add("red_cost_model", "MATZOV", "LWE.estimate", {"red_cost_model": "MATZOV"})
        add("red_shape_model", "GSA", "LWE.estimate", {"red_shape_model": "GSA"})

    for label, _ in K.max_beta_grid(profile):
        add("conf.max_beta", label, max_beta_call, {"conf_max_beta": int(label)})

    # determinism check: identical configuration twice
    add("determinism", "repeat#1", det_call, {})
    add("determinism", "repeat#2", det_call, {})

    return runs


# ------------------------------------------------------------- resolution


def resolve_red_cost_model(label):
    """Reconstruct a ReductionCost instance from its label (worker side)."""
    from estimator.reduction import (
        ABFKSW20,
        ABLR21,
        ADPS16,
        BDGL16,
        ChaLoy21,
        CheNgu12,
        GJ21,
        Kyber,
        LaaMosPol14,
        MATZOV,
    )

    if "(" in label:
        base, rest = label.split("(", 1)
        nn = rest.split("nn='")[1].rstrip("')")
        cls = {"Kyber": Kyber, "GJ21": GJ21, "MATZOV": MATZOV}[base]
        return cls(nn=nn)
    simple = {
        "CheNgu12": CheNgu12(),
        "BDGL16": BDGL16(),
        "LaaMosPol14": LaaMosPol14(),
        "ABFKSW20": ABFKSW20(),
        "ABLR21": ABLR21(),
        "ADPS16-classical": ADPS16(mode="classical"),
        "ADPS16-quantum": ADPS16(mode="quantum"),
        "Kyber": Kyber(),
        "GJ21": GJ21(),
        "MATZOV": MATZOV(),
        "ChaLoy21": ChaLoy21(),
    }
    return simple[label]


def resolve_red_shape_model(label):
    from estimator.simulator import CN11, GSA, LGSA, ZGSA

    return {"GSA": GSA, "CN11": CN11, "ZGSA": ZGSA, "LGSA": LGSA}[label]


# ------------------------------------------------------------- execution


def execute_run(spec):
    """Execute one run spec; returns the JSON record (also appended to the
    run log by the parent to keep the log single-writer)."""
    import estimator
    from estimator import LWE, NTRU, SIS

    from .schemes_conf import SCHEMES

    params, family, _ = SCHEMES[spec["scheme"]]
    kwargs = dict(spec["kwargs"])

    saved_conf = estimator.conf.max_beta
    if "conf_max_beta" in kwargs:
        v = kwargs.pop("conf_max_beta")
        estimator.conf.max_beta = v
        estimator.lwe_dual.max_beta_global = v
        estimator.lwe_primal.max_beta_global = v

    t0 = time.time()
    error = None
    attacks = {}
    try:
        if spec["call"] == "LWE.estimate":
            res = LWE.estimate(
                params,
                red_cost_model=resolve_red_cost_model(kwargs["red_cost_model"])
                if "red_cost_model" in kwargs
                else resolve_red_cost_model("MATZOV"),
                red_shape_model=resolve_red_shape_model(kwargs["red_shape_model"])
                if "red_shape_model" in kwargs
                else resolve_red_shape_model("GSA"),
                deny_list=("arora-gb", "bkw"),
                quiet=True,
            )
        elif spec["call"] == "SIS.estimate":
            res = SIS.estimate(
                params,
                red_cost_model=resolve_red_cost_model(kwargs["red_cost_model"])
                if "red_cost_model" in kwargs
                else resolve_red_cost_model("MATZOV"),
                red_shape_model=resolve_red_shape_model(kwargs["red_shape_model"])
                if "red_shape_model" in kwargs
                else resolve_red_shape_model("GSA"),
                quiet=True,
            )
        elif spec["call"] == "NTRU.estimate":
            res = NTRU.estimate(
                params,
                red_cost_model=resolve_red_cost_model(kwargs["red_cost_model"])
                if "red_cost_model" in kwargs
                else resolve_red_cost_model("MATZOV"),
                red_shape_model=resolve_red_shape_model(kwargs["red_shape_model"])
                if "red_shape_model" in kwargs
                else resolve_red_shape_model("ZGSA"),
                quiet=True,
            )
        elif spec["call"] == "LWE.dual_hybrid_ejk20":
            from estimator.lwe_dual import dual_hybrid as dual_hybrid_ejk20

            res = dual_hybrid_ejk20(
                params,
                red_cost_model=resolve_red_cost_model(
                    kwargs.get("red_cost_model", "MATZOV")
                ),
                success_probability=kwargs.get("success_probability", 0.99),
                mitm_optimization=kwargs.get("mitm_optimization", False),
                opt_step=kwargs.get("opt_step", 8),
                fft=kwargs.get("fft", False),
            )
        elif spec["call"] == "LWE.dual_matzov":
            # LWE.dual_hybrid == lwe_dual.matsov (MATZOV FFT dual attack)
            res = LWE.dual_hybrid(
                params,
                red_cost_model=resolve_red_cost_model(
                    kwargs.get("red_cost_model", "MATZOV")
                ),
            )
        elif spec["call"] == "LWE.dual":
            res = LWE.dual(
                params,
                red_cost_model=resolve_red_cost_model(
                    kwargs.get("red_cost_model", "MATZOV")
                ),
                success_probability=kwargs.get("success_probability", 0.99),
            )
        elif spec["call"] == "LWE.primal_usvp":
            res = LWE.primal_usvp(
                params,
                red_cost_model=resolve_red_cost_model(
                    kwargs.get("red_cost_model", "MATZOV")
                ),
                red_shape_model=resolve_red_shape_model(kwargs.get("red_shape_model", "GSA")),
                optimize_d=kwargs.get("optimize_d", True),
            )
        elif spec["call"] == "LWE.primal_bdd":
            res = LWE.primal_bdd(
                params,
                red_cost_model=resolve_red_cost_model(
                    kwargs.get("red_cost_model", "MATZOV")
                ),
                red_shape_model=resolve_red_shape_model(kwargs.get("red_shape_model", "GSA")),
            )
        elif spec["call"] == "SIS.lattice":
            res = SIS.lattice(
                params,
                red_cost_model=resolve_red_cost_model(
                    kwargs.get("red_cost_model", "MATZOV")
                ),
                red_shape_model=resolve_red_shape_model(kwargs.get("red_shape_model", "GSA")),
            )
        else:
            raise ValueError(f"unknown call {spec['call']}")
        # Per-attack calls return a single Cost; .estimate returns {name: Cost}.
        if hasattr(res, "keys") and "rop" in res:            # Key single-cost runs by the harness call name so that e.g. the
            # EJK20 dual-hybrid ("dual_hybrid_ejk20") never merges with the
            # estimator's default-path "dual_hybrid" (= MATZOV FFT dual).
            call_key = spec["call"].replace("LWE.", "").replace("SIS.", "")
            if call_key == "dual_matzov":
                call_key = "dual_hybrid_matzov"
            attacks = {call_key: jsonify_cost(res)}
        else:
            attacks = {}
            for k, v in res.items():
                if hasattr(v, "keys") and "rop" in v:
                    attacks[k] = jsonify_cost(v)
    except Exception as e:  # noqa: BLE001 — every failure must be logged, not lost
        error = f"{type(e).__name__}: {e}"
    finally:
        if "conf_max_beta" in spec["kwargs"]:
            estimator.conf.max_beta = saved_conf
            estimator.lwe_dual.max_beta_global = saved_conf
            estimator.lwe_primal.max_beta_global = saved_conf

    record = {
        "run_id": hashlib.sha1(
            json.dumps(spec, sort_keys=True, default=str).encode()
            + str(t0).encode()
        ).hexdigest()[:12],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(time.time() - t0, 2),
        "error": error
        or (
            # The estimator's batch_estimate swallows internal exceptions and
            # prints only a stderr warning; a run that comes back with no
            # successful attack is recorded as a silent failure, never as a
            # missing number.
            "silent-failure: estimator returned no successful attack "
            "(internal exception swallowed by batch_estimate catch_exceptions)"
            if not attacks
            else None
        ),
        "attacks": attacks,
        **{k: spec[k] for k in ("scheme", "family", "knob", "value", "call", "kwargs", "profile")},
    }
    return record


def _worker(spec):
    return execute_run(spec)


def run_sweep(scheme_name, profile="fast", workers=None, out_dir=None):
    """Run all univariate sweeps for one scheme and write
    results/sensitivity_<scheme>.json."""
    from .schemes_conf import SCHEMES

    runs = build_runs(scheme_name, profile=profile)
    workers = workers or min(4, mp.cpu_count())

    t0 = time.time()
    if workers > 1:
        # Each worker is a forked process; the estimator+sage import is shared
        # via COW.  maxtasksperchild=1 keeps runs isolated (sage caches can
        # grow) at the cost of re-forking, which is cheap after the first fork.
        with mp.Pool(workers, maxtasksperchild=1) as pool:
            records = pool.map(_worker, runs, chunksize=1)
    else:
        records = [execute_run(r) for r in runs]

    for r in records:
        append_run_log(r)

    meta = {
        "scheme": scheme_name,
        "family": SCHEMES[scheme_name][1],
        "provenance": SCHEMES[scheme_name][2],
        "profile": profile,
        "harness_version": __import__("trust").VERSION,
        "n_runs": len(records),
        "n_errors": sum(1 for r in records if r["error"]),
        "wall_time_s": round(time.time() - t0, 1),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": _machine_meta(),
        "nist_category": None,
    }
    doc = {"meta": meta, "runs": records}
    out_dir = out_dir or RESULTS_DIR
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"sensitivity_{scheme_name.replace('/', '_')}.json")
    with open(path, "w") as f:
        json.dump(doc, f, indent=1)
    return doc


# ------------------------------------------------------------- aggregation


def best_attack_cost(record):
    """log2 cost of the cheapest attack vector in a run (None if none)."""
    vals = [a["rop_log2"] for a in record["attacks"].values() if a.get("rop_log2") is not None]
    return min(vals) if vals else None


def aggregate(doc):
    """Per attack vector: list of rop_log2 over all successful runs.
    Returns {attack: {'values': [...], 'min','max','median'}} plus a
    'best_attack' series across runs."""
    per_attack = {}
    best = []
    for r in doc["runs"]:
        if r["error"]:
            continue
        for name, a in r["attacks"].items():
            if a.get("rop_log2") is not None:
                per_attack.setdefault(name, []).append(a["rop_log2"])
        b = best_attack_cost(r)
        if b is not None:
            best.append(b)
    agg = {}
    for name, vals in sorted(per_attack.items()):
        agg[name] = {
            "n": len(vals),
            "min": min(vals),
            "max": max(vals),
            "median": statistics.median(vals),
            "spread": max(vals) - min(vals),
        }
    agg["__best_attack__"] = {
        "n": len(best),
        "min": min(best),
        "max": max(best),
        "median": statistics.median(best),
        "spread": max(best) - min(best),
    }
    return agg


def determinism_diff(doc):
    """Return list of (field, v1, v2) differences between the two identical
    determinism runs (empty if fully deterministic)."""
    reps = [
        r
        for r in doc["runs"]
        if r["knob"] == "determinism" and not r["error"]
    ]
    if len(reps) < 2:
        return ["incomplete determinism pair"]
    a, b = reps[0]["attacks"], reps[1]["attacks"]
    diffs = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            diffs.append((k, a.get(k), b.get(k)))
    return diffs
