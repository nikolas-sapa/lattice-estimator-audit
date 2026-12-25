"""g6k-patches/apply.py — apply the arm64 (Apple Silicon) build patches.

The upstream g6k (github.com/fplll/g6k) does not build on arm64 macOS
out of the box.  This script applies the four required fixes:

1. kernel/simd.h + kernel/bdgl_sieve.cpp: guard `#include <immintrin.h>`
   behind G6K_NO_IMMINTRIN (the header is x86-only; on arm64 its
   inclusion is a hard error).
2. kernel/simd.h: GCC's `__builtin_shuffle` does not exist in clang;
   provide a runtime-index emulation shim (used only when
   G6K_NO_IMMINTRIN paths are active).
3. kernel/fht_lsh.cpp: `float c[multi_hash] = {0}` is a VLA
   initialisation (illegal in C++); replace with an explicit memset.

Idempotent: safe to run multiple times.
"""
from __future__ import annotations

import sys


def patch(path: str, old: str, new: str, required: bool = True):
    with open(path) as f:
        src = f.read()
    if new in src:
        print(f"  already patched: {path}")
        return
    if old not in src:
        if required:
            raise RuntimeError(f"pattern not found in {path}")
        return
    with open(path, "w") as f:
        f.write(src.replace(old, new, 1))
    print(f"  patched: {path}")


SHIM = '''
// --- clang/arm64 compatibility shim (added by g6k-build.sh) ---
template <typename Vec>
static inline Vec g6k_shuffle(const Vec &a, const Vec &mask) {
  Vec r;
  for (std::size_t i = 0; i < sizeof(Vec)/sizeof(a[0]); ++i) r[i] = a[mask[i]];
  return r;
}
template <typename Vec>
static inline Vec g6k_shuffle(const Vec &a, const Vec &b, const Vec &mask) {
  Vec r;
  for (std::size_t i = 0; i < sizeof(Vec)/sizeof(a[0]); ++i)
    r[i] = (int)sizeof(Vec)/sizeof(a[0]) <= mask[i] ? b[mask[i]] : a[mask[i]];
  return r;
}
namespace Simd {'''


def main():
    # 1a. simd.h: include guard + shim (the shim sits inside the header so
    # all translation units see it)
    p = "kernel/simd.h"
    with open(p) as f:
        src = f.read()
    if "g6k_shuffle" not in src:
        src = src.replace("#include <immintrin.h>",
                          "#ifndef G6K_NO_IMMINTRIN\n#include <immintrin.h>\n#endif",
                          1)
        # insert the shim right before the first 'namespace Simd {'
        idx = src.index("namespace Simd {")
        src = src.replace("namespace Simd {", SHIM, 1)
        with open(p, "w") as f:
            f.write(src)
        print("  patched: kernel/simd.h (shim + include guard)")
    else:
        print("  already patched: kernel/simd.h")

    # 1b. bdgl_sieve.cpp: same include guard
    p = "kernel/bdgl_sieve.cpp"
    with open(p) as f:
        src = f.read()
    if "G6K_NO_IMMINTRIN" not in src:
        src = src.replace("#include <immintrin.h>",
                          "#ifndef G6K_NO_IMMINTRIN\n#include <immintrin.h>\n#endif",
                          1)
        with open(p, "w") as f:
            f.write(src)
        print("  patched: kernel/bdgl_sieve.cpp (include guard)")
    else:
        print("  already patched: kernel/bdgl_sieve.cpp")

    # 1c. simd.inl: use the shim at call sites
    p = "kernel/simd.inl"
    with open(p) as f:
        src2 = f.read()
    if "__builtin_shuffle(" in src2:
        src2 = src2.replace("__builtin_shuffle(", "g6k_shuffle(")
        with open(p, "w") as f:
            f.write(src2)
        print("  patched: kernel/simd.inl (call sites)")
    else:
        print("  already patched: kernel/simd.inl")

    # 1b2. siever.pyx: the "long double" GSO fallback is not built into
    # fpylll on this setup; route everything through "double"/"dd".
    p = "g6k/siever.pyx"
    with open(p) as f:
        src2 = f.read()
    changed = False
    if "long double" in src2:
        src2 = src2.replace('float_type = "long double"', 'float_type = "double"')
        changed = True
        print("  patched: g6k/siever.pyx (long double fallback)")
    # this fpylll build has no 'dd' either
    if 'float_type = "dd"' in src2:
        src2 = src2.replace('float_type = "dd"', 'float_type = "double"')
        changed = True
        print("  patched: g6k/siever.pyx (dd fallback)")
    if changed:
        with open(p, "w") as f:
            f.write(src2)

    # 1c2. setup.py: compile flags for the cython module (C++17 and the
    # arm64 include guard)
    p = "setup.py"
    with open(p) as f:
        src2 = f.read()
    if "G6K_NO_IMMINTRIN" not in src2:
        src2 = src2.replace('extra_compile_args = ["-std=c++11"]',
                            'extra_compile_args = ["-std=c++17", "-DG6K_NO_IMMINTRIN=1"]')
        with open(p, "w") as f:
            f.write(src2)
        print("  patched: setup.py (compile flags)")
    else:
        print("  already patched: setup.py")

    # 1d. simd.inl: memcpy address-of-vector-element patterns
    # (clang rejects `&vec[idx]`; route via base pointer + byte offset)
    p = "kernel/simd.inl"
    with open(p) as f:
        src2 = f.read()
    repl = [
        ("memcpy(&p2, &res[8], sizeof(p2));",
         "memcpy(&p2, reinterpret_cast<const char*>(&res) + 8 * sizeof(int16_t), sizeof(p2));"),
        ("memcpy(&out[0], &in[0], sizeof(Vec8s));",
         "memcpy(reinterpret_cast<char*>(&out), reinterpret_cast<const char*>(&in), sizeof(Vec8s));"),
        ("memcpy(&out[8], &in[0], sizeof(Vec8s));",
         "memcpy(reinterpret_cast<char*>(&out) + sizeof(Vec8s), reinterpret_cast<const char*>(&in), sizeof(Vec8s));"),
        ("memcpy(&last, &in[8], sizeof(Vec8s));",
         "memcpy(&last, reinterpret_cast<const char*>(&in) + 8 * sizeof(int16_t), sizeof(Vec8s));"),
        ("memcpy(&last_mask, &mask[8], sizeof(Vec8s));",
         "memcpy(&last_mask, reinterpret_cast<const char*>(&mask) + 8 * sizeof(int16_t), sizeof(Vec8s));"),
        ("memcpy(&result[8], &res_2, sizeof(Vec8s));",
         "memcpy(reinterpret_cast<char*>(&result) + 8 * sizeof(int16_t), &res_2, sizeof(Vec8s));"),
    ]
    for old_s, new_s in repl:
        src2 = src2.replace(old_s, new_s)
    with open(p, "w") as f:
        f.write(src2)
    print("  patched: kernel/simd.inl (memcpy patterns)")

    # 2. fht_lsh.cpp: VLA initialisation
    p = "kernel/fht_lsh.cpp"
    with open(p) as f:
        src = f.read()
    if "memset(c, 0, sizeof(c))" not in src:
        src = src.replace("float c[multi_hash] = {0};",
                          "float c[multi_hash]; memset(c, 0, sizeof(c));", 1)
        with open(p, "w") as f:
            f.write(src)
        print("  patched: kernel/fht_lsh.cpp (VLA init)")
    else:
        print("  already patched: kernel/fht_lsh.cpp")


if __name__ == "__main__":
    main()
