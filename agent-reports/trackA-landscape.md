# Agent Report: Track A — Cryptanalysis of Standardized Constructions (Phase I) — condensed
Full text in session transcript. Labels from agent.

## NIST PQC
- ML-KEM/Kyber: no scheme-level break. Implementation/fault wave: KyberSlash (2024/1049, minutes-scale recovery on Pi 2/M4) [V]; Hertzbleed (USENIX'22, SIKE CVE-2022-23823) [V]; decryption-failure attack 2^37 on Kyber-512 under non-CBD noise, ~3000 failures (ePrint 2024/1979) [V]; fault attacks 2025–26: Keyber (2026/2766), clock-glitch keygen (2026/3527), "Default Correct" comparison glitch (2026/2069), faulty-Keccak TIFS 2025 [V]; masked-impl single-trace recoveries (2023/1587, 2023/1084) [V].
- ML-DSA: rejected-signature leakage (2025/582); correction faults (2024/138, 2024/238) [V]. NIST IR 8545: no algorithmic weakness.
- SLH-DSA: SHA-256 DM-SPR forgery analysis, ~40-bit concrete dent, infeasible compute (2022/1061) [V]; tight proof exists (2024/910).
- FN-DSA/Falcon: single-trace Gaussian-sampler attacks: 2025/146, 2025/319, 2025/2159, 2024/2043 [V]. Side-channel weak point of the standards.
- HQC: 5th PQC algorithm, March 2025 [V]; no practical scheme break; dense implementation-attack literature (2023/102, 2023/1626, 2024/1715, TCHES'24 SASCA) [V].

## Symmetric standards
- AES: biclique ~2^126 best full-round; 7/8-round impossible-differential SOTA [V]. Margin thick.
- SHA-2/3: SHA-256 preimage ~52/64 steps (secondary-sourced); SHA-3 preimages 5/6 rounds (ePrint 2025/439) [V].
- Ascon (SP 800-232, Aug 2025): 6-round key recovery 2^40; first 7-round conditional-cube key recovery (arXiv:2508.15172) [V]; differential-linear lines 2024/255, 2025/1632, 2025/1029 [V]. Margin: 12 vs 7 rounds.
- ChaCha: 7-round 2^183.54, 7.25-round 2^223.9 (ePrint 2025/428, 2025/1830, ToSC'24) [V].
- AES-GCM: nonce-reuse forbidden attack understood; birthday-bound debates (2024/1111) [V].

## Legacy
- RSA-260 (862-bit) factored Sept 2026 (AI-agent-orchestrated); RSA-896 (270 digits) via GPU CADO-NFS, ~2048 GPUs / 10 days (saweis.net) [V]. No threat to RSA-2048.
- TNFS records: 512-bit F_p^4, 521-bit F_p^6 [V]. ECDLP record 114-bit rho [V]. Rainbow killed by Beullens CRYPTO 2022, laptop-scale [V].

## Lightweight
- PRESENT: improved linear (2024/113) [V]; Xoodyak 7-round conditional cube [V]; Grain-128AEAD active, no headline break [V].

## Gaps for small team
1. Round-reduced Ascon: 7.5/8-round key recovery, SAT/SMT-assisted [I].
2. ChaCha PNB 7/7.5-round refinement [I].
3. ML-KEM decryption-failure margin under realistic distributions [I].
4. Software-emulated fault attacks on standardized PQC reference code (2026 wave shows surfaces remain) [I].
5. Single-trace SASCA against newly standardized HQC [I].

Sources: eprint 2024/1049; hertzbleed.com; usenix sec22-wang-yingchen; eprint 2023/1952, 2024/1979, 2023/1587, 2023/1084, 2026/2766, 2026/3527, 2026/2069, 2025/582, 2024/138, 2024/238, 2022/1061, 2024/910, 2025/146, 2025/319, 2025/2159, 2024/2043, 2023/102, 2023/1626, 2024/1715; NIST IR 8545; eprint 2024/255, 2025/1632, arXiv:2508.15172, 2025/1029; SP 800-232; eprint 2025/428, 2025/1830, ToSC 11626; eprint 2025/439; eprint 2024/1111; eprint 2022/214; saweis.net/posts/rsa-896.html; eprint 2024/113, 2026/205.
