"""
Trust-harness tests (Phase A, H1).

Run with the sage-env python:
    cd ~/crypto-deep-research && ./micromamba run -p ./sage-env python -m pytest trust/tests -x -q

(a) regression anchor: the verified Kyber-512 baseline
    LWE.estimate(Kyber512, RC.BDGL16, deny_list=('arora-gb','bkw')) must give
    dual_hybrid rop ≈ 2^142.2 (tolerance ±0.3 bits, i.e. [142.2 ± 0.3] — the
    ENVIRONMENT.md-verified value is 2^142.1605).
(b) non-degenerate sweep: different knob values must produce different model
    outputs (red_cost_model and red_shape_model at minimum).
(c) JSON schema validity of sensitivity_<scheme>.json documents.
"""

import json
import os
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "estimator"))
sys.path.insert(0, PROJ)

import pytest  # noqa: E402

from trust.harness import (  # noqa: E402
    aggregate,
    best_attack_cost,
    execute_run,
    jsonify_cost,
)
from trust.schemes_conf import SCHEMES  # noqa: E402

KYBER512_DH_ROP_LOG2 = 142.1605  # ENVIRONMENT.md-verified baseline (2^142.2)
TOL_BITS = 0.3


@pytest.fixture(scope="session")
def kyber512():
    return SCHEMES["Kyber512"][0]


def test_a_baseline_regression_anchor(kyber512):
    """(a) Reproduce the verified Kyber-512 dual_hybrid baseline 2^142.2."""
    from estimator import LWE, RC

    res = LWE.estimate(kyber512, red_cost_model=RC.BDGL16, deny_list=("arora-gb", "bkw"), quiet=True)
    got = float(res["dual_hybrid"]["rop"].log(2))
    assert abs(got - KYBER512_DH_ROP_LOG2) <= TOL_BITS, f"dual_hybrid {got} vs baseline {KYBER512_DH_ROP_LOG2}"


def test_b1_nondegenerate_red_cost_model(kyber512):
    """(b) Sweeping red_cost_model must change the model output."""
    from estimator import LWE

    a = LWE.dual_hybrid(kyber512, red_cost_model=__import__("trust.harness", fromlist=["x"]).resolve_red_cost_model("CheNgu12"))
    b = LWE.dual_hybrid(kyber512, red_cost_model=__import__("trust.harness", fromlist=["x"]).resolve_red_cost_model("MATZOV"))
    assert abs(float(a["rop"].log(2)) - float(b["rop"].log(2))) > 0.01


def test_b2_nondegenerate_red_shape_model(kyber512):
    """(b) Sweeping red_shape_model must change the primal usvp output."""
    from estimator import LWE

    a = LWE.primal_usvp(kyber512, red_shape_model="gsa")
    b = LWE.primal_usvp(kyber512, red_shape_model="cn11")
    assert abs(float(a["rop"].log(2)) - float(b["rop"].log(2))) > 0.01


def test_c_json_schema(tmp_path):
    """(c) sensitivity_<scheme>.json documents must satisfy the schema:
    meta with provenance/env, runs with run_id/timestamp/knob/value/call/
    attacks{attack:{rop_log2,...}} and error field; every recorded attack
    carries a float or null rop_log2."""
    doc = execute_run(
        {
            "scheme": "Kyber512",
            "family": "LWE",
            "knob": "schema-probe",
            "value": "probe",
            "call": "LWE.dual",
            "kwargs": {},
            "profile": "fast",
        }
    )
    path = tmp_path / "probe.json"
    path.write_text(json.dumps({"meta": {"scheme": "Kyber512"}, "runs": [doc]}))

    loaded = json.loads(path.read_text())
    assert set(loaded) == {"meta", "runs"}
    for r in loaded["runs"]:
        for key in ("run_id", "timestamp", "scheme", "family", "knob", "value", "call", "kwargs", "profile", "elapsed_s", "error", "attacks"):
            assert key in r, f"missing {key}"
        for attack, fields in r["attacks"].items():
            assert isinstance(attack, str) and attack
            assert "rop_log2" in fields
            assert fields["rop_log2"] is None or isinstance(fields["rop_log2"], float)
    assert doc["error"] is None
    assert best_attack_cost(doc) is not None


def test_c2_jsonify_cost_handles_infinity():
    from estimator import LWE

    c = LWE.dual_hybrid(SCHEMES["Kyber512"][0], red_cost_model=__import__("trust.harness", fromlist=["x"]).resolve_red_cost_model("MATZOV"))
    j = jsonify_cost(c)
    assert isinstance(j["rop_log2"], float)
    for key in ("mem_log2", "red_log2"):
        assert key not in j or j[key] is None or isinstance(j[key], float)


def test_d_aggregate_math():
    """Aggregates: median/min/max over recorded values only; errors excluded."""
    doc = {
        "meta": {},
        "runs": [
            {"error": None, "attacks": {"dual_hybrid": {"rop_log2": 140.0}}},
            {"error": None, "attacks": {"dual_hybrid": {"rop_log2": 142.0}}},
            {"error": None, "attacks": {"dual_hybrid": {"rop_log2": 146.0}}},
            {"error": "boom", "attacks": {}},
        ],
    }
    agg = aggregate(doc)
    assert agg["dual_hybrid"]["min"] == 140.0
    assert agg["dual_hybrid"]["max"] == 146.0
    assert agg["dual_hybrid"]["median"] == 142.0
    assert agg["dual_hybrid"]["spread"] == pytest.approx(6.0)
    assert agg["__best_attack__"]["spread"] == pytest.approx(6.0)
