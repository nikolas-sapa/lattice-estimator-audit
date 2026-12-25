"""dualattacks.run_seed — single-seed experiment (run in a subprocess).

Isolating each seed in a subprocess protects the grid runner from
unrecoverable fplll C++ aborts (e.g. "infinite loop in babai"); failed
seeds are logged as failures by the caller.
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

from dualattacks.reduction import gen_instance, kernel_basis, reduce_basis
from dualattacks.predictions import predicted_cdf_params


def run_one(n: int, alpha: float, dist: str, seed: int, q: int = 3329,
            block_size: int = 20, float_type: str = "double",
            max_loops: int = 0) -> dict:
    sigma = alpha * q
    A, s, e, b = gen_instance(n, q, sigma, seed=seed, dist=dist)
    B = kernel_basis(A, q)
    Br = reduce_basis(B, block_size=block_size, float_type=float_type,
                      max_loops=max_loops)
    # correct-guess score: S = sum_i cos(2*pi*<v_i, b>/q); since
    # <v_i, A> = 0 this depends only on the error e (mod q).
    z = np.asarray(Br, dtype=np.float64) @ np.asarray(b, dtype=np.float64)
    S = float(np.sum(np.cos(2.0 * np.pi * z / q)))
    p1 = predicted_cdf_params(Br, sigma, q, model="M1")
    p2 = predicted_cdf_params(Br, sigma, q, model="M2")
    return {
        "n": n, "alpha": alpha, "q": q, "dist": dist, "seed": int(seed),
        "sigma": sigma, "score": S,
        "pred_M1": {"mean": p1["mean"], "std": p1["std"], "var": p1["var"]},
        "pred_M2": {"mean": p2["mean"], "std": p2["std"], "var": p2["var"]},
        "min_norm": float(min(
            __import__("numpy").linalg.norm(Br, axis=1))),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--alpha", type=float, required=True)
    p.add_argument("--dist", type=str, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--q", type=int, default=3329)
    p.add_argument("--block", type=int, default=20)
    p.add_argument("--out", type=str, default=None)
    p.add_argument("--float-type", type=str, default="double")
    p.add_argument("--max-loops", type=int, default=0)
    args = p.parse_args()
    res = run_one(args.n, args.alpha, args.dist, args.seed,
                  q=args.q, block_size=args.block,
                  float_type=args.float_type,
                  max_loops=args.max_loops)
    if args.out:
        with open(args.out, "w") as f:
            json.dump(res, f)
    else:
        print(json.dumps(res))


if __name__ == "__main__":
    main()
