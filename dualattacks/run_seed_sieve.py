"""dualattacks.run_seed_sieve — sieve-regime experiment (single seed).

Same LWE setup as run_seed (pre-registered grid), but the dual vectors
come from a g6k sieve output: the BKZ-reduced kernel basis's sublattice
is sieved and the db vectors (basis-coefficient form) are used as the
dual-vector set.  The db contains ~2^{0.2*d} vectors of the d-dim
sieving sublattice — far more, and differently distributed, than the
basis vectors used by the BKZ-only path.
"""
from __future__ import annotations

import json

import numpy as np

from dualattacks.reduction import gen_instance, kernel_basis, reduce_basis
from dualattacks.predictions import predicted_cdf_params


import os
import sys

_G6K_SRC = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "dualattacks", "g6k-src")
if os.path.isdir(_G6K_SRC) and _G6K_SRC not in sys.path:
    sys.path.insert(0, _G6K_SRC)


def run_one(n: int, alpha: float, dist: str, seed: int, q: int = 3329,
            block_size: int = 20, sieve_dim: int = 56,
            save_db: str | None = None) -> dict:
    from g6k import Siever  # deferred: heavy import

    sigma = alpha * q
    A, s, e, b = gen_instance(n, q, sigma, seed=seed, dist=dist)
    Br = reduce_basis(kernel_basis(A, q), block_size=block_size)
    m = Br.shape[0]

    # sieve on the first min(m, sieve_dim) coordinates of the reduced
    # basis (the db then contains short vectors of that sublattice)
    d = min(m, sieve_dim)
    from fpylll import IntegerMatrix as _IM
    from g6k import SieverParams
    _Bim = _IM.from_matrix([[int(x) for x in row] for row in Br])
    S_siev = Siever(_Bim, SieverParams(threads=1))
    S_siev.initialize_local(0, 0, d)
    S_siev.bgj1_sieve()

    # db vectors: coefficient vectors w.r.t. the reduced basis rows
    # [0, d); convert to actual kernel-lattice vectors via Br.
    coeffs = np.array(list(S_siev.itervalues()), dtype=np.int64)  # (N, d)
    V = np.asarray(coeffs @ np.asarray(Br[:d], dtype=np.int64))

    # correct-guess score: S = sum_i cos(2*pi*<v_i, b>/q)
    z = V @ np.asarray(b, dtype=np.float64)
    score = float(np.sum(np.cos(2.0 * np.pi * z / q)))

    p1 = predicted_cdf_params(V, sigma, q, model="M1")
    p2 = predicted_cdf_params(V, sigma, q, model="M2")
    res = {
        "n": n, "alpha": alpha, "q": q, "dist": dist, "seed": int(seed),
        "sigma": float(sigma), "sieve_dim": d,
        "db_size": int(V.shape[0]), "score": float(score),
        "pred_M1": {"mean": float(p1["mean"]), "std": float(p1["std"])},
        "pred_M2": {"mean": float(p2["mean"]), "std": float(p2["std"])},
    }
    if save_db:
        # Persist the actual sieve db (full lifted kernel vectors, int64)
        # plus the metadata needed to re-score it offline.  Used by the
        # within-db / repetition-regime experiments (F2/F5).
        import os
        import numpy as _np
        os.makedirs(os.path.dirname(save_db) or ".", exist_ok=True)
        _np.savez_compressed(save_db, V=V.astype(np.int64))
        res["db_path"] = save_db
    return res


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--alpha", type=float, required=True)
    p.add_argument("--dist", type=str, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--q", type=int, default=3329)
    p.add_argument("--block", type=int, default=20)
    p.add_argument("--out", type=str, default=None)
    p.add_argument("--save-db", type=str, default=None,
                   help="path to .npz where the raw sieve db is saved")
    args = p.parse_args()
    res = run_one(args.n, args.alpha, args.dist, args.seed, q=args.q,
                  block_size=args.block, save_db=args.save_db)
    if args.out:
        with open(args.out, "w") as f:
            json.dump(res, f)
    else:
        print(json.dumps(res))


if __name__ == "__main__":
    main()
