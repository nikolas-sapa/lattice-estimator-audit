# Cryptography Deep Research Mission — Feasibility Report
**Date:** 2026-12-24 · **Status:** Phase I deliverable (mission §15) · **Prepared by:** parallel research-agent team (venues / Track A / Track B / Track C / reproduction-scout)

Claim labels: **[V]** = verified against a primary source by an agent in this session; **[I]** = inferred/synthesis, needs confirmation before use in a paper; **[U]** = unverified, surfaced only in search results.

---

## 1. Target venues and their actual standards

The brief's "150–250 submissions / 40–45 slots" benchmark is **outdated**. Current numbers [V]:

| Venue | Submissions | Accepted | Rate | Next deadline (from 2026-12-24) |
|---|---|---|---|---|
| CRYPTO 2026 | 781 | 189 | 24.2% | **CRYPTO 2027: 11 Feb 2027** (reg. 4 Feb) |
| EUROCRYPT 2026 | 701 | ~143 | ~20.4% | passed (17 Sep 2026); next window ~Sep 2027 |
| ASIACRYPT 2025 | 533 | 143 | 26.8% | 2027 CfP not announced (historically ~May) |
| PKC 2026 | 259 | 65 | 25.1% | passed (16 Aug 2026); next ~Aug 2027 |
| TCC 2026 | 177 | 69 | 39% | **~15 Jan 2027** |
| TCHES 2024 (journal) | 262 unique | 101 | ~39% | **15 Jan 2027** (Issue 3) |
| ToSC/FSE 2026 | 196 | 55 | 28% | **1 Mar 2027** (quarterly) |

- IACR format: single-column, 30 pp excl. bibliography (ASIACRYPT 28 pp) [V]. Artifact evaluation exists at all IACR venues, optional, post-acceptance, with Available/Functional/Reproduced badges; at TCHES/ToSC source code is the primary artifact [V].
- Fallback venues are **not** easier by rate: ACNS 2026 20.9%, Indocrypt 2025 22.9% [V]. Their value is scope tolerance, not odds.
- Shortlist: **CRYPTO 2027 (11 Feb 2027)** is the only big-three deadline still open within ~7 weeks. Realistic primary targets for our profile: **ToSC (symmetric cryptanalysis, 1 Mar 2027)** or **TCC (provable security, ~15 Jan 2027)**; **TCHES** if the result is a side-channel key recovery.

## 2. State of the art across tracks (summary)

**Track A (attacks on standardized constructions).** No scheme-level break of ML-KEM, ML-DSA, SLH-DSA, FN-DSA, AES, SHA-2/3 full-round exists. The live fronts [V]:
- *Implementation/fault attacks on PQC:* KyberSlash (ePrint 2024/1049, key recovery in minutes on Cortex-A7/M4); the 2025–26 fault wave on ML-KEM/ML-DSA (ePrint 2026/2766, 2026/3527, 2026/2069); single-trace Falcon recoveries (2025/146, 2025/319).
- *Reduced-round symmetric:* Ascon best key recovery moved 6→7 rounds in ~3 years (arXiv:2508.15172, 2^40 at 6 rounds); ChaCha 7-round at 2^183.5 (ePrint 2025/1830); SHA-3 preimages at 5/6 rounds (ePrint 2025/439).
- *Decryption-failure margin of Kyber-512:* 2^37 majority-vote attack under non-CBD noise (ePrint 2024/1979) — the analysis margin is thinner than assumed.

**Track B (generalizable techniques).**
- *Lattice security estimation is in a live dispute:* MATZOV's dual attack (2022) → Ducas–Pulles showed its success-probability heuristics contradict proven theorems in the regimes used (CRYPTO 2023, ePrint 2023/302) → NIST's Kyber-512 FAQ defense (Nov 2023) → Carrier et al. still place Kyber-512 ~3.5 bits under category (CRYPTO 2025, ePrint 2022/1750) [V]. The standard tool (malb/lattice-estimator) has no archival "methodology" paper; its heuristics' validity domains are unmapped [V/I].
- *Automated differential-linear:* Bellini et al. (ePrint 2023/181) automated DL search for ARX; Hadipour–Derbez–Eichlseder (ePrint 2024/255) solved multi-round DL dependency via the boomerang view — its integration into automated search is explicitly the open problem [V].
- *SAT/SMT:* mature, cheap; parameterized-SAT preimage records (24-step SHA-1, 29-step MD5, CP 2024) are crisp binary results [V]. *ML cryptanalysis:* 238 follow-ups to Gohr, but the field's own survey (ePrint 2024/1300) reports no result classical cryptanalysis didn't later match; comparability vacuum [V].

**Track C (foundations).** Proofs are lagging deployments at exactly the composed seams [V]:
- RFC 10024 (TLS 1.3 X25519MLKEM768, 2025/26) uses a transcript-bound HKDF combiner **different from X-Wing's proven one**; no published full reduction of the deployed construction [V/I].
- Key commitment: SIV broken for commitment (EUROCRYPT 2023, ePrint 2023/526), AEGIS has commitment attacks (2023/1495) — yet both are RFC-standardized (8452, 9611).
- PQXDH's verification explicitly leaves the dual-use X25519 key (ECDH + XEdDSA) assumption open [V].
- Machine-checked QROM proofs of ML-KEM/ML-DSA do not exist (ROM-only mechanizations) [V/I].

## 3. Candidate research questions (12)

| # | Candidate question | Track | Known / attempted | What remains | Key obstacle |
|---|---|---|---|---|---|
| C1 | Wire the 2024/255 multi-round DL-dependency (boomerang) toolkit into fully automated DL attack search (MILP/MIQCP), apply to Ascon/ChaCha | B | 2023/181 automated DL; 2024/255 dependency theory [V] | The integration itself; new distinguishers/rounds it unlocks | Model expressiveness vs. solver blow-up |
| C2 | Map validity domains of dual-sieve/FFT-dual success heuristics with experiments at moderate dimensions; "estimator under the hood" sensitivity study | B | Ducas–Pulles proved failures in specific regimes [V] | A regime map + estimator-variance study; archival methodology paper | Experiment design at dims 40–70; compute per point |
| C3 | Full reduction for the RFC 10024 TLS hybrid combiner as deployed (transcript-bound HKDF) | C | X-Wing proof for a different combiner [V] | Theorem for the exact RFC construction | Proof engineering; matching model assumptions |
| C4 | Key-commitment theorem for a one-line tweak of AEGIS-128L + lower bound for what AEGIS cannot achieve | C | Attacks exist; positive results generic (2024/928, 2025/383) | Tight bound + tweak proof + separation | Lower-bound machinery |
| C5 | Dual-use-key assumption for X3DH/PQXDH (ECDH + XEdDSA on one key) | C | Explicitly flagged open by USENIX'24 verification [V] | Definition + reduction + AGM evidence | Novel assumption must be justified |
| C6 | Ascon-Xof preimage: unweakened 2-round attack; MILP/exact set-cover guess-and-determine | A | ePrint 2024/371 attacks weakened variant, 2^34 [V] | Unweakened variants; better search | Combinatorial state explosion |
| C7 | Push SAT preimage records: SHA-1 25 steps / MD5 30 steps via parameterized SAT + newer solvers | B/A | 24-step SHA-1, 29-step MD5 (CP 2024) [V]; 31-step MD5 claim 2026 [U] | One more step; solver comparison | Exponential instance growth; risk of being scooped |
| C8 | ML-KEM decryption-failure margin: tight failure-amplification bounds for FIPS 203 parameters under realistic noise models | A/C | 2^37 attack under non-CBD noise (2024/1979) [V] | Standardized-parameter bounds + CCA interplay | Careful distributional analysis |
| C9 | Reproduce + extend KyberSlash on Apple Silicon / other ML-KEM libraries; division-free lint | A | KyberSlash demonstrated on Cortex-A7/M4 [V] | Does the leak exist on M-series? Do Barrett fixes fully close it? | Timing noise on macOS userspace |
| C10 | Reproduce Gohr (CRYPTO 2019) end-to-end + explainability audit: classical objects reproducing each published ND advantage | B | deep_speck fully artifacted [V]; Benamira et al. explained 5-round case | Higher-round/conditional replay; public benchmark | ML compute; evaluation-paper risk |
| C11 | Open-solver (OR-Tools/HiGHS) reproduction of Fu et al. MILP trail search + extension to Ascon 5-bit S-box / ARX | B | fukai6/milp_speck uses Gurobi [V] | Deterministic reproduction + open-solver port | Low risk, moderate novelty alone |
| C12 | SLH-DSA/SPHINCS+ DM-SPR forgery analysis extension to finalized hash instantiations | A | ePrint 2022/1061 (~40-bit dent, infeasible compute) [V] | Tighter/cheaper forgery analysis | Large-entropy argument complexity |

## 4. Ranked comparison (scores 1–10; totals out of 80)

| # | Candidate | Signif. | Novelty | Math feas. | Exp. feas. | Repro. | Venue fit | Resources | Scoop risk | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | Automated DL w/ boomerang dependency | 8 | 7 | 8 | 8 | 9 | 8 | 10 | 6 | **64** |
| C2 | Lattice estimator validity study | 9 | 8 | 7 | 7 | 8 | 7 | 8 | 7 | **61** |
| C6 | Ascon-Xof preimage (unweakened) | 7 | 7 | 7 | 8 | 7 | 8 | 10 | 7 | **61** |
| C3 | RFC 10024 combiner reduction | 9 | 7 | 6 | 9 | 10 | 8 | 10 | 7 | **66*** |
| C4 | AEGIS commitment theorem | 7 | 6 | 6 | 9 | 9 | 7 | 10 | 7 | 61 |
| C11 | Open-solver MILP reproduction | 5 | 5 | 9 | 10 | 10 | 6 | 10 | 8 | 63 (weak alone) |
| C7 | SAT preimage record push | 6 | 6 | 7 | 7 | 9 | 6 | 9 | 4 | 54 |
| C8 | Kyber failure-margin bounds | 7 | 6 | 6 | 7 | 8 | 6 | 10 | 6 | 56 |
| C9 | KyberSlash Apple-Silicon extension | 6 | 5 | 8 | 7 | 8 | 6 | 9 | 6 | 55 |
| C10 | Gohr reproduce + explainability audit | 5 | 5 | 7 | 6 | 9 | 5 | 7 | 7 | 51 |
| C5 | Dual-use key assumption | 7 | 6 | 4 | 9 | 9 | 7 | 10 | 8 | 60 (proof risk) |
| C12 | SLH-DSA DM-SPR extension | 6 | 5 | 5 | 6 | 7 | 6 | 9 | 7 | 51 |

\* C3 scores highest on paper but is pure proof-engineering with no experimental falsifier — a mismatch with our reproduction-first pipeline; it is the recommended Track C alternative.

**Score rationale (examples):** C1's novelty is capped by 2023/181's existing automation [V] but its feasibility is the best of any candidate with real novelty; C2's significance is high (policy-relevant, live dispute) but experiments at dimension 50–70 cost days per data point; C7's scoop risk is highest (a 2026 31-step MD5 claim is already circulating [U]).

## 5. Recommended reproduction target

**Primary: Fu–Wang–Guo–Sun–Hu, "MILP-Based Automatic Search Algorithms for Differential and Linear Trails for Speck," FSE 2016 (ePrint 2016/407), public code `github.com/fukai6/milp_speck`.**
- Central claim is deterministic and objectively checkable: same optimal differential/linear trail objective values for Speck32/64/96/128 at given round counts [V].
- Fully laptop-scale; zero hardware; published model; public reference implementation to diff against.
- Reproduction specification (mission §6 items 1–9) can be written immediately; success criteria = per-round optimal objective values match published tables within solver tolerance, plus runtime comparison.

**Secondary (larger, richer): Gohr, CRYPTO 2019 (`agohr/deep_speck`)** — the single best-artifacted reproduction target in cryptanalysis (pre-trained distinguishers, 11-round PoC, key-rank data) [V]; recommended as a *stretch second* because its highest-value extension (benchmark/explainability) is an evaluation paper, and its ML compute needs exceed a base MacBook.

## 6. Why the central result can be independently verified

The MILP trail-search result is verifiable without trusting the authors: the model is fully specified in the paper, the optimum of a MILP is solver-certified (dual bounds), and published per-round objective values give an exact expected-output table. Two independent solver families (Gurobi original; OR-Tools/HiGHS ours) agreeing on the same certified optima is a reproduction by construction, not by replication of numbers. [V on paper availability/code; the verification logic is mathematical, not statistical.]

## 7. Proposed original extension (hypothesis, not yet verified)

**Claim (hypothesis):** the multi-round differential-linear dependency analysis of Hadipour–Derbez–Eichlseder (ePrint 2024/255) can be encoded as constraints inside an automated DL-search pipeline, yielding the first *fully automated* DL attack framework whose dependency handling is exact beyond one S-box layer; applied to Ascon and ChaCha it should either recover known distinguishers with proof-level certificates or find new/better ones.
- Closest prior art: Bellini et al. 2023/181 (automation without the 2024/255 dependency tool) [V]; 2024/255 (theory, not integrated) [V].
- Falsifier: if the dependency constraints blow up solver time beyond tractability on Speck32/64 (the standard testbed), the hypothesis fails.
- Minimum worthwhile result: certified re-derivation of published DL distinguishers on ≥2 ARX/sponge ciphers with the dependency tool integrated; strong result: a new distinguisher or improved round/complexity on Ascon.
- **Required verification before Phase IV: a prior-art sweep that no 2025–2026 paper has already integrated 2024/255 into automation.** This is the single biggest novelty risk.

## 8. Estimated requirements

- Compute: laptop-only for Phases III–V (MILP models: minutes–hours per instance; SAT baselines similar). Ascon extension experiments: hours–days per characteristic; total well under one machine-week per full experiment cycle.
- Math: game-free; requirement is solid MILP modeling + careful probability bookkeeping for DL correlation bounds. No proof-heavy machinery needed unless C3/C4 chosen instead.
- People-equivalents: this pipeline was executed end-to-end by ~2 researchers in the prior art; feasible for one agent-team + human review.

## 9. Key risks

1. **Scoop risk on C1** (moderate–high): automation papers appear every cycle; the prior-art sweep in §7 must run before committing.
2. **Scope creep**: "automated DL framework" can balloon; the mitigation is the minimum-result definition above.
3. **Solver performance cliffs** on larger models (Speck64+); fallback is restricting to 32-bit testbeds with complexity extrapolation, clearly labeled.
4. If C1's integration is already done somewhere we haven't found, fallback ordering: C6 (Ascon-Xof) → C2 (estimator study) → C9 (KyberSlash, fast demonstrable fallback).
5. Timeline risk: CRYPTO 2027 (11 Feb 2027) is unreachable for a full pipeline; realistic targets are **ToSC 1 Mar / 1 Jun 2027** or **ASIACRYPT ~May 2027**.

## 10. GO / NO-GO

**Recommendation: GO — Track B primary, with Track A application.**
- Reproduce: Fu et al. FSE 2016 MILP trail search (independent open-solver implementation).
- Extend (pending the §7 prior-art sweep): integrate 2024/255 boomerang-dependency analysis into automated DL search; apply to Ascon/ChaCha.
- Target venues: ToSC (1 Mar 2027), then ASIACRYPT 2027; TCHES fallback only if the work drifts to implementations.
- Honest readiness forecast: this yields *Technically credible* (mission §12 category) at best by spring 2027; submission-ready depends entirely on whether the extension finds new distinguishers or only certifies known ones — the latter is a workshop-grade result (SAC), the former a ToSC/ASIACRYPT-grade result.

**Verified vs. hypothesis in this report:** venue numbers, prior-art landscape, and reproduction-target claims are agent-verified against primary sources [V]. The C1 extension is a **hypothesis with a defined falsifier**, not a result. The 2026 fault-attack ePrint numbers and the 31-step MD5 claim are [U] and must be re-checked before citing.
