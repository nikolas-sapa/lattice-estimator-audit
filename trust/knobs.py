"""
Knob registry for the lattice-estimator, discovered by reading the vendored
source (./estimator @ 6876cd014402e136663b93143283fae37c455ff7, 2026-12-24).

Every knob below is *exposed by the estimator API*; knobs that are NOT exposed
are listed in NON_EXPOSED at the bottom and are reported (not approximated) in
SENSITIVITY.md, per project rules.

Each KnobSpec has:
    name          — our label for the knob
    description   — what the knob models, with estimator source reference
    default       — the estimator's default
    applies_to    — which call paths accept it
    grid(profile) — values to sweep (callables/values), "fast" or "lite" profile
"""

from functools import partial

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
from estimator.simulator import CN11, GSA, LGSA, ZGSA

# The NN sub-models accepted by ReductionCost classes Kyber/GJ21/MATZOV
# (reduction.py NN_AGPS dicts, lines ~716 and ~972).  Each combines a bucketing
# strategy (all_pairs / list_decoding / random_buckets) with a cost metric
# (classical / dw = depth-x-width quantum / g / ge19 / naive_classical /
# naive_quantum / t_count = gate counts).
NN_SUBMODELS_FULL = [
    "list_decoding-classical",
    "list_decoding-dw",        # quantum depth-width metric
    "list_decoding-ge19",
    "list_decoding-t_count",   # gate-count metric
    "list_decoding-naive_classical",
    "all_pairs-classical",     # Kyber paper's choice
    "random_buckets-classical",
]
NN_SUBMODELS_LITE = [
    "list_decoding-classical",
    "list_decoding-dw",
    "list_decoding-t_count",
    "all_pairs-classical",
]


class KnobSpec:
    def __init__(self, name, description, default, applies_to, grid):
        self.name = name
        self.description = description
        self.default = default
        self.applies_to = applies_to
        self._grid = grid

    def grid(self, profile):
        return self._grid(profile)


# --- knob value constructors -------------------------------------------------

def red_cost_models(profile):
    """All ReductionCost implementations exposed as RC.* singletons
    (reduction.py, class RC line ~1035), incl. ADPS16 in both modes.
    `CheNgu12` (Chaumet–Nguyen, 2^0.292β-style core-SVP), `BDGL16` (BDGL16
    sieving, verified Kyber-512 baseline model), `LaaMosPol14`,
    `ABFKSW20`, `ABLR21` (poly-space models), `ADPS16('classical')` and
    `ADPS16('quantum')` (core-SVP 2^0.292β / 2^0.265β), `Kyber`, `GJ21`,
    `MATZOV` (the estimator's default; AGPS20+MATZOV22 sieve costing with
    memory-aware runtime), `ChaLoy21`."""
    return [
        ("CheNgu12", CheNgu12()),
        ("BDGL16", BDGL16()),
        ("LaaMosPol14", LaaMosPol14()),
        ("ABFKSW20", ABFKSW20()),
        ("ABLR21", ABLR21()),
        ("ADPS16-classical", ADPS16(mode="classical")),
        ("ADPS16-quantum", ADPS16(mode="quantum")),
        ("Kyber", Kyber()),
        ("GJ21", GJ21()),
        ("MATZOV", MATZOV()),
        ("ChaLoy21", ChaLoy21()),
    ]


def red_shape_models(profile):
    """BKZ shape simulators in simulator.py (classes at lines 90/120/152/254;
    strings normalised by simulator.normalize()): GSA (geometric-series
    assumption), CN11 (Chen–Nguyen 2011 prediction), ZGSA (z-shape GSA,
    [AC:DucPol22]), LGSA (lattice GSA).  Affects primal attacks (usvp, bdd,
    hybrids) and SIS.lattice; dual attacks do not accept a shape model
    (lwe_dual.py signatures)."""
    return [("GSA", GSA), ("CN11", CN11), ("ZGSA", ZGSA), ("LGSA", LGSA)]


def nn_grid(profile):
    """Nearest-neighbour sub-model of the Kyber/GJ21/MATZOV reduction-cost
    classes: ReductionCost.__init__(nn=...) (reduction.py ~740)."""
    if profile == "fast":
        subs = NN_SUBMODELS_FULL
        bases = ("Kyber", "GJ21", "MATZOV")
    elif profile == "lite":
        subs = NN_SUBMODELS_LITE
        bases = ("MATZOV",)
    else:  # tiny
        subs = ["list_decoding-classical", "list_decoding-dw", "all_pairs-classical"]
        bases = ("MATZOV",)
    out = []
    for base_name, base in (("Kyber", Kyber), ("GJ21", GJ21), ("MATZOV", MATZOV)):
        if base_name not in bases:
            continue
        for sub in subs:
            out.append((f"{base_name}(nn='{sub}')", base(nn=sub)))
    return out


def opt_step_grid(profile):
    """dual_hybrid opt_step (lwe_dual.py ~264, docstring ~337): coarseness of
    the ζ (guessing dimension) / β local-minimum search.  Default 8.  Smaller
    = finer search (more robust against local irregularities), larger = the
    estimator authors' suggested remedy when 'the cost seems suspiciously
    high'.  Acts as the honest multistart axis: different opt_step values send
    the gradient-descent optimizer down different trajectories."""
    if profile == "fast":
        return [(str(v), v) for v in (1, 2, 4, 8, 16)]
    return [(str(v), v) for v in (4, 16)]  # lite/tiny; 8 = default covered elsewhere


def success_probability_grid(profile):
    """Target success probability of the dual / dual_hybrid attacks
    (lwe_dual.py dual() and DualHybrid.__call__, default 0.99).  Lower target
    probability -> fewer repetitions amplified back via prob.amplify()."""
    if profile == "fast":
        return [("0.51", 0.51), ("0.90", 0.90), ("0.99", 0.99), ("0.999", 0.999)]
    return [("0.51", 0.51), ("0.99", 0.99)]


def mitm_grid(profile):
    """dual_hybrid mitm_optimization (lwe_dual.py ~759): solver for the
    reduced instance.  False = exhaustive search (default); 'analytical' /
    'numerical' = MITM costing (conf.mitm_opt default 'analytical')."""
    return [("False", False), ("analytical", "analytical"), ("numerical", "numerical")]


def fft_grid(profile):
    """dual_hybrid fft (lwe_dual.py ~761): use the FFT distinguisher of
    [AC:GuoJoh21] as in MATZOV's dual attack (ignored for sparse secrets)."""
    return [("False", False), ("True", True)]


def optimize_d_grid(profile):
    """primal_usvp optimize_d (lwe_primal.py ~176): also optimise the lattice
    dimension d (default True).  Turning it off changes the optimizer's search
    space (another honest multistart axis)."""
    return [("True", True), ("False", False)]


def max_beta_grid(profile):
    """conf.max_beta (conf.py): upper bound on the BKZ block size the
    optimizers may consider (default 1754).  This is the estimator's global
    optimizer-search-range knob; a too-low value can truncate the search and
    under-estimate costs (the range-artifact phenomenon of prior art)."""
    return [("1024", 1024), ("1754", 1754)]


KNOBS = {
    "red_cost_model": KnobSpec(
        "red_cost_model",
        red_cost_models.__doc__,
        "RC.MATZOV (conf.py)",
        ["LWE.estimate", "SIS.estimate", "NTRU.estimate", "all per-attack calls"],
        red_cost_models,
    ),
    "red_shape_model": KnobSpec(
        "red_shape_model",
        red_shape_models.__doc__,
        "GSA (conf.py); NTRU defaults to ZGSA",
        ["LWE.estimate (primal attacks)", "SIS.estimate", "NTRU.estimate"],
        red_shape_models,
    ),
    "nn_search_cost": KnobSpec(
        "nn_search_cost",
        nn_grid.__doc__,
        "list_decoding-classical (Kyber class: 'classical')",
        ["LWE.dual_hybrid (= MATZOV FFT dual)", "SIS.lattice (via red_cost_model instance)"],
        nn_grid,
    ),
    "opt_step": KnobSpec(
        "opt_step",
        opt_step_grid.__doc__ + "  NOTE: only the EspJouKha20 dual-hybrid "
        "(estimator.lwe_dual.dual_hybrid, swept here as LWE.dual_hybrid_ejk20) "
        "exposes opt_step; the MATZOV FFT dual attack that LWE.estimate runs "
        "as 'dual_hybrid' has its optimizer ranges hard-coded.",
        8,
        ["estimator.lwe_dual.dual_hybrid"],
        opt_step_grid,
    ),
    "success_probability": KnobSpec(
        "success_probability",
        success_probability_grid.__doc__,
        0.99,
        ["LWE.dual", "estimator.lwe_dual.dual_hybrid"],
        success_probability_grid,
    ),
    "mitm_optimization": KnobSpec(
        "mitm_optimization", mitm_grid.__doc__, False, ["estimator.lwe_dual.dual_hybrid"], mitm_grid
    ),
    "fft": KnobSpec("fft", fft_grid.__doc__, False, ["estimator.lwe_dual.dual_hybrid"], fft_grid),
    "optimize_d": KnobSpec(
        "optimize_d", optimize_d_grid.__doc__, True, ["LWE.primal_usvp"], optimize_d_grid
    ),
    "conf.max_beta": KnobSpec(
        "conf.max_beta", max_beta_grid.__doc__, 1754, ["global (all optimizers)"], max_beta_grid
    ),
    "determinism": KnobSpec(
        "determinism",
        "Perturbation mode: the estimator exposes no RNG, no optimizer seed and "
        "no float-tolerance entry point (verified by source inspection of "
        "util.local_minimum, prob.py, io.py; sage's RR precision is fixed at 53 "
        "bits and cannot be set through the API).  We therefore (a) re-run the "
        "identical configuration and diff the outputs (determinism check), and "
        "(b) emulate multistart through the documented optimizer arguments "
        "opt_step / optimize_d / success_probability (their own knobs).",
        "n/a",
        ["all"],
        lambda profile: [("repeat", None)],
    ),
}

# Knobs the project spec asks about that the estimator API does NOT expose.
# Reported verbatim in SENSITIVITY.md; never approximated.
NON_EXPOSED = {
    "memory_cost_model (RAM vs gate models as a switchable knob)": (
        "Not exposed. The estimator reports memory per run as the 'mem' field "
        "(elements mod q; Cost.register_impermanent in lwe_dual.py/lwe_primal.py). "
        "RAM-vs-gate costing is not a switchable knob; it enters implicitly "
        "through the reduction-cost class (RC.Kyber/GJ21/MATZOV embed "
        "memory-dependent gate costing and their 't_count'/'naive' NN submodels "
        "count gates) and through the ADPS16 vs gate-model choice.  We therefore "
        "record 'mem' for every run and let the red_cost_model / nn_search_cost "
        "sweeps stand in for the memory-model axis."
    ),
    "optimizer seed": (
        "Not exposed: all optimizers (util.local_minimum, "
        "util.early_abort_range) are deterministic gradient/binary searches "
        "with no RNG entry point.  Multistart is emulated via opt_step / "
        "optimize_d / success_probability sweeps."
    ),
    "float tolerance / numerical precision": (
        "Not exposed: sage's RR has fixed 53-bit precision; the estimator "
        "accepts no precision or tolerance argument anywhere in its public API."
    ),
    "early_abort_range patience / step functions (dual attacks)": (
        "Hard-coded in lwe_dual.py (~line 662-670: patience=3, step "
        "functions fixed); not a parameter."
    ),
    "dual-attack red_shape_model": (
        "LWE.dual / LWE.dual_hybrid do not accept a shape model (fixed GSA "
        "internally); only primal attacks and SIS accept red_shape_model."
    ),
    "CBA (cost-of-BKZ-with-abort) tuning": (
        "The estimator has no CBA-style optimizer; its optimizers are "
        "local_minimum/early_abort_range with the knobs above."
    ),
    "dual-attack optimizer knobs on the default-path dual attack": (
        "Naming discovery: `LWE.dual_hybrid` (and the 'dual_hybrid' attack of "
        "LWE.estimate) is `lwe_dual.matsov`, the MATZOV-FFT dual attack, whose "
        "optimizer ranges (early_abort step functions, local_minimum "
        "precision=1) are hard-coded; opt_step/mitm/fft exist only on the "
        "EspJouKha20 dual-hybrid (estimator.lwe_dual.dual_hybrid), which is "
        "NOT part of LWE.estimate's default suite in this HEAD. Both are swept."
    ),
    "RC.Kyber x dual attacks compatibility": (
        "FINDING (estimator bug): RC.Kyber cannot cost the dual attacks in this "
        "HEAD — dual_hybrid calls short_vectors(sieve_dim=...) but "
        "Kyber.short_vectors() lacks that kwarg (reduction.py ~813), so "
        "LWE.estimate drops the dual_hybrid vector whenever "
        "red_cost_model=RC.Kyber(*). Logged as missing attack, not fabricated."
    ),
}
