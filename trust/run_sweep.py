"""
CLI: python -m trust.run_sweep --schemes Kyber512,ML-DSA-44 --profile fast [--workers 4]
"""

import argparse

from .harness import run_sweep
from .schemes_conf import SCHEMES


def main():
    ap = argparse.ArgumentParser(description="Run Phase A univariate sensitivity sweeps")
    ap.add_argument("--schemes", required=True, help="comma-separated names from trust.schemes_conf")
    ap.add_argument("--profile", default="fast", choices=["fast", "lite", "tiny"])
    ap.add_argument("--workers", type=int, default=None, help="parallel runs per scheme")
    args = ap.parse_args()

    for name in args.schemes.split(","):
        name = name.strip()
        if name not in SCHEMES:
            raise SystemExit(f"unknown scheme {name!r}; known: {', '.join(SCHEMES)}")
        doc = run_sweep(name, profile=args.profile, workers=args.workers)
        meta = doc["meta"]
        print(
            f"[{name}] done: {meta['n_runs']} runs, {meta['n_errors']} errors, "
            f"{meta['wall_time_s']} s"
        )


if __name__ == "__main__":
    main()
