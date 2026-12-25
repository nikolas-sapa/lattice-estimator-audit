"""
Scheme registry.  Parameters are taken from the estimator's own schemes.py
where it exposes the scheme; the estimator's per-scheme source comments carry
the official-spec citations.  Schemes missing from schemes.py are constructed
here from the official specification, with the spec cited in the comment.

Family dispatch:
    LWEParameters -> LWE.estimate + per-attack LWE.* calls
    SISParameters -> SIS.estimate + per-attack SIS.* calls
    NTRUParameters-> NTRU.estimate (wraps the LWE primal attacks)
"""

from estimator.schemes import (
    Dilithium2_MSIS_StrUnf,
    Dilithium3_MSIS_StrUnf,
    Dilithium5_MSIS_StrUnf,
    Frodo640,
    Frodo976,
    Frodo1344,
    Kyber512,
    Kyber768,
    Kyber1024,
    NTRUHRSS701Enc,
)
from estimator.lwe_parameters import LWEParameters
from estimator.nd import DiscreteGaussian

# NIST category thresholds in log2 classical gates (NIST PQC FAQ; the Kyber-512
# FAQ explicitly compares 2^142.2 against the 2^143 Category-1 bound, using
# MAXDEPTH 2^64 gate accounting: Cat-1 = 2^143, Cat-3 = 2^207, Cat-5 = 2^272).
NIST_CATEGORY = {
    "Kyber512": ("Cat1", 143.0),
    "Kyber768": ("Cat3", 207.0),
    "Kyber1024": ("Cat5", 272.0),
    "ML-DSA-44": ("Cat1", 143.0),
    "ML-DSA-65": ("Cat3", 207.0),
    "ML-DSA-87": ("Cat5", 272.0),
    "Frodo640": ("Cat1", 143.0),
    "Frodo976": ("Cat3", 207.0),
    "Frodo1344": ("Cat5", 272.0),
    "NTRU-HRSS-701": ("Cat1", 143.0),
    "Hawk-512": ("Cat1", 143.0),
    "Hawk-1024": ("Cat5", 272.0),
}

# name -> (params_object, family, provenance)
SCHEMES = {
    # --- exposed by estimator/schemes.py (params + citations are verbatim from
    # there; e.g. Kyber512 cites the ML-KEM/Kyber round-3 specification,
    # Table 1; Frodo cites the FrodoKEM spec; NTRU-HRSS-701 the NTRU round-3
    # submission) ---
    "Kyber512": (Kyber512, "LWE", "estimator/schemes.py (Kyber round-3 spec, Table 1)"),
    "Kyber768": (Kyber768, "LWE", "estimator/schemes.py (Kyber round-3 spec, Table 1)"),
    "Kyber1024": (Kyber1024, "LWE", "estimator/schemes.py (Kyber round-3 spec, Table 1)"),
    # ML-DSA: the estimator models ML-DSA's unforgeability instances (MSIS,
    # strong/wide-unforgeable variants) as SISParameters taken from the
    # Dilithium round-3 specification, Table 2 p.15 & App. C.3 (see
    # schemes.py comment at the Dilithium block).  We use the strong-unforgeable
    # instance, the conservative of the two per variant.
    "ML-DSA-44": (
        Dilithium2_MSIS_StrUnf,
        "SIS",
        "estimator/schemes.py Dilithium2_MSIS_StrUnf (Dilithium round-3 spec, Table 2 p.15, Eq. (8); ML-DSA = FIPS 204)",
    ),
    "ML-DSA-65": (
        Dilithium3_MSIS_StrUnf,
        "SIS",
        "estimator/schemes.py Dilithium3_MSIS_StrUnf (Dilithium round-3 spec, Table 2 p.15, Eq. (8); ML-DSA = FIPS 204)",
    ),
    "ML-DSA-87": (
        Dilithium5_MSIS_StrUnf,
        "SIS",
        "estimator/schemes.py Dilithium5_MSIS_StrUnf (Dilithium round-3 spec, Table 2 p.15, Eq. (8); ML-DSA = FIPS 204)",
    ),
    "Frodo640": (Frodo640, "LWE", "estimator/schemes.py (FrodoKEM spec)"),
    "Frodo976": (Frodo976, "LWE", "estimator/schemes.py (FrodoKEM spec)"),
    "Frodo1344": (Frodo1344, "LWE", "estimator/schemes.py (FrodoKEM spec)"),
    "NTRU-HRSS-701": (
        NTRUHRSS701Enc,
        "NTRU",
        "estimator/schemes.py NTRUHRSS701Enc (NTRU-HRSS round-3 submission)",
    ),
    # --- constructed (not in schemes.py) ---
    # Hawk-512 / Hawk-1024: Hawk's key security is an instance of the (Gram)
    # lattice-isomorphism problem on the pk matrix Q = B*B, "the NTRU modulus
    # is one" (HAWK Specification v1.1, hawk-sign.info/hawk-spec.pdf, Sec. 4.1
    # around Eq. (22); parameter table = Table 4).  The estimator cannot
    # express LIP, so we estimate a q-ary surrogate: the pk stores the Gram
    # entries modulo powers of two (Table 4 bit lengths: HAWK-512 q00/q01/q11
    # high lengths 9/12/15; HAWK-1024: 10/14/17); we take the coarsest such
    # modulus q = 2^{k(q11)} as the q-ary modulus and the key-recovery
    # deviation sigma_krsec (Table 4: 1.425 resp. 1.974) as the secret/noise
    # standard deviation.  This is a *surrogate*: absolute costs are only as
    # meaningful as the LWE-ification, but H1's object of study is the knob
    # spread, which is well-defined for any fixed parameter family.
    # Surrogate flagged in SENSITIVITY.md (section "Modeling caveats").
    "Hawk-512": (
        LWEParameters(
            n=512,
            q=2 ** 15,
            Xs=DiscreteGaussian(1.425),
            Xe=DiscreteGaussian(1.425),
            m=512,
            tag="Hawk-512 (surrogate)",
        ),
        "LWE",
        "constructed: HAWK Specification v1.1 Table 4 (sigma_krsec=1.425, n=512, pk bit lengths q00/q01/q11 = 9/12/15); LIP->q-ary surrogate, see comment",
    ),
    "Hawk-1024": (
        LWEParameters(
            n=1024,
            q=2 ** 17,
            Xs=DiscreteGaussian(1.974),
            Xe=DiscreteGaussian(1.974),
            m=1024,
            tag="Hawk-1024 (surrogate)",
        ),
        "LWE",
        "constructed: HAWK Specification v1.1 Table 4 (sigma_krsec=1.974, n=1024, pk bit lengths q00/q01/q11 = 10/14/17); LIP->q-ary surrogate, see comment",
    ),
}
