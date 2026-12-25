# Agent Report: Reproduction-Target Scout (Phase I)
Full report by the `repro` agent, 2026-12-24. [VERIFIED]/[INFERRED] labels preserved from source.

## Ranked shortlist
1. **Gohr, CRYPTO 2019 — neural Speck32/64 (ePrint 2019/037, repo `agohr/deep_speck`)** [VERIFIED repo+README]: pre-trained distinguishers 5–8 rounds; 11-round key-recovery PoC (`test_key_recovery.py`); 9-round key-rank data at 32–128 ciphertext pairs; C++ checkers for 5-round DDT and 8-round transition probabilities, <1 day on a standard PC. Independent PyTorch reproduction: `superdora214/gohr_pytorch_reproduce`. Extensions: NASA line (ePrint 2020/1620, `AI-Lab-Y/NASA`), Bao et al. CHES 2022 (ePrint 2021/719).
2. **KyberSlash (ePrint 2024/1049)** [VERIFIED abstract]: secret-dependent division in Kyber reference decoder; key recovery "within minutes" on Raspberry Pi 2 / Cortex-M4; patches Dec 2023–Sep 2024. Extension: Apple Silicon timing, other libraries, Barrett-fix positive control. Site kyberslash.cr.yp.to (fetch failed; ePrint authoritative).
3. **Zaikin, CP 2024 — parameterized-SAT preimage records** [VERIFIED LIPIcs]: first 24-step SHA-1 and 29-step MD5 inversions via Kissat + tuning + cube-and-conquer. Tools: `vegard/sha1-sat`. Unverified 2026 claim of 31-step MD5 (ePrint 2026/3229) — treat as needing confirmation.
4. **Ascon-Xof preimages (ePrint 2024/371)** [VERIFIED abstract]: 2-round attack ~2^34 (secondary-sourced number); fully implemented; **weakened variant only (IV=0, no round constants)**. No public repo found.
5. **Fu et al., FSE 2016 — MILP trail search for Speck (ePrint 2016/407, `fukai6/milp_speck`, Gurobi)**: deterministic, checkable optima; designated open-solver (OR-Tools/HiGHS) extension target.
6. LWE estimator drift study (ePrint 2015/046; `malb/lattice-estimator`). 7. G6K small-dimension benchmarks (ePrint 2019/089; `fplll/g6k`). 8. ChaCha PNB / Grain-128AEAD — compute-heavy, weak fit.

## Bottom line
#1 best artifacted; #2 cheapest and most headline-relevant; #5 lowest-risk deterministic reproduction (selected as primary in feasibility report).

Sources: eprint 2024/1049; eprint 2024/371; github.com/agohr/deep_speck; eprint 2019/037; eprint 2020/1620; eprint 2021/719; drops.dagstuhl.de LIPIcs vol 307 CP 2024; eprint 2016/407; eprint 2015/046; eprint 2019/089; eprint 2023/134; eprint 2021/1537; eprint 2025/1830; eprint 2021/439; eprint 2017/622; eprint 2010/617.
