"""
trust/ — Trust Regimes harness for the malb/lattice-estimator (Phase A, hypothesis H1).

This package ONLY READS the vendored estimator (./estimator, git HEAD
6876cd014402e136663b93143283fae37c455ff7); it never modifies it.

Modules:
    knobs            — registry of every estimator knob that the API exposes,
                       each with its discovered name, default, and meaning
                       (documented from the estimator source, with file:line
                       references).
    schemes_conf     — scheme registry: parameters taken from
                       estimator/schemes.py where available, otherwise
                       constructed from the official specification (source
                       cited in comments).
    harness          — univariate sweep engine + seed/tolerance perturbation
                       mode + JSON logging (results/sensitivity_<scheme>.json
                       and results/run_log.jsonl).
    summarize        — aggregation (min/max/median per attack vector) and the
                       SENSITIVITY.md tables.
    run_sweep        — CLI entry point.

Logging discipline (project rule): every number in any table is derived from a
run record in results/run_log.jsonl; nothing is hand-entered.
"""

VERSION = "0.1.0"
