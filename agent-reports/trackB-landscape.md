# Agent Report: Track B — Generalizable Cryptanalysis Techniques (Phase I)
Condensed from the full `trackB` agent report, 2026-12-24. Full text in session transcript.

## 1. Lattice reduction & concrete security estimation
- Baseline: Alkim et al. 2016 core-SVP costing (2^0.292β classical, 2^0.265β quantum); Kyber-512 ≈ 118 bits [V: NIST FAQ].
- Sieving SOTA: G6K (EUROCRYPT 2019); Ducas–Galbraith–Prest–Yu ASIACRYPT 2019; GPU tensor-core sieving, SVP record dim ~180 (ePrint 2021/141, exact dim INFERRED).
- **The MATZOV dispute (defining event 2022–2026):** MATZOV 2022 claimed dual attack lowers Kyber-512 to ~2^137.5 gates [V]; Ducas–Pulles (CRYPTO 2023, ePrint 2023/302) proved its success heuristics contradict formal theorems in the used regimes [V]; NIST Kyber-512 FAQ (Nov 2023) defends ~2^142.2 + 20–40 bits memory cost [V]; Bernstein critiques; Carrier et al. (CRYPTO 2025, ePrint 2022/1750) still ~3.5 bits under category [V]; provable-correctness line Pouly et al. EC'24, Qu–Xu AC'25, ePrint 2026/2166 [I].
- **Open gaps:** (1) archival methodology paper for `malb/lattice-estimator` (validity domains, documented 1.08-bit grid artifacts in ML-KEM fork); (2) memory-cost formalization; (3) validity-domain certificates for FFT-dual heuristics per regime.

## 2. SAT/SMT cryptanalysis
- SOTA: Zaikin CP 2024 parameterized-SAT records (24-step SHA-1, 29-step MD5) [V]; Qin et al. ASIACRYPT 2022 MitM preimages, 4-round Keccak-512 [V]; Sun et al. FSE 2016 ARX MILP model [V]; Bellini et al. CT-RSA 2023 fully automated DL for ARX (ePrint 2023/181) [V]; solver comparison ePrint 2024/105 [V].
- Open: tight CNF/SMT encodings for modular addition; 5-round Keccak preimages; standardized SAT benchmarks.

## 3. ML-assisted cryptanalysis
- Gohr CRYPTO 2019 origin [V]; survey of 238 follow-ups (ePrint 2024/1300) [V]; mechanistic explanations: Benamira et al. EC'2021 (NN ≈ conditional DDT), Bao et al. 2023/1391 [V].
- Honest verdict: ND attacks reached SOTA distinguishers to 7 rounds, practical 12–13-round Speck32/64 key recovery, but Gohr's 11-round time later surpassed classically; no production-primitive break beyond classical; comparability vacuum [V].
- Open: public benchmark w/ mandatory classical baselines; explainability-driven classical replay; honest-budget scaling experiments.

## 4. Differential-linear frameworks
- Langford–Hellman '94; Leurent partitioning SAC'16; DLCT ASIACRYPT 2019 (dependency to 1 S-box layer) [V]; Beierle–Leander–Todo CRYPTO 2020 [V]; **Hadipour–Derbez–Eichlseder ePrint 2024/255: multi-round dependency via boomerang view, named open problem = integration into automated search [V]**.
- Open: provable correlation bounds inside automated search; automated partitioning/conditional differentials; end-to-end ARX pipeline.

## Ranking for small team
1. Lattice concrete-security estimation (feasibility high, novelty high, policy-relevant)
2. Differential-linear automation w/ 2024/255 toolkit (feasibility high, novelty medium-high)
3. SAT/SMT (feasibility high, novelty medium)
4. ML-assisted (feasibility medium, hype risk high)

Sources: zenodo 6493704 (MATZOV); csrc Kyber-512 FAQ; blog.cr.yp.to 20231003/20231125; eprint 2023/302, 2023/1850, 2022/1750, 2022/656, 2021/570, 2019/089, 2021/141, 2015/046, 2025/304; dagstuhl CP 2024; eprint 2022/1714, 2016/407, 2023/181, 2024/105, 2024/1300, 2021/287, 2023/1391, 2020/1620, 2021/311, 2021/1017, 2021/719, 2019/256, 2020/775, 2024/255, 2015/968.
