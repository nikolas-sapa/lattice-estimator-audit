# Agent Report: Track C — Provable Security (Phase I) — condensed
Full text in session transcript. Labels from agent.

## Tight reductions
- HHK modular FO framework backbone (TCC 2017). "Failing gracefully" (AC'22) handles imperfect correctness [V].
- Glaeser–Hofheinz–Stebila 2025: tight multi-challenge security for salted FO (SFO⊥′, FrodoKEM) ROM+QROM [V]. Jaeger–Kumar memory-tight multi-challenge (2023/314) [V]. Ge–Shan–Xue qCCA-tight FO variants (2023/792) [V].
- **Barbosa et al. CRYPTO 2023 (ePrint 2023/246): fixed a real gap in FSwA/Dilithium proofs, EasyCrypt-mechanized (ROM only)** [V] — cautionary datapoint.
- Ascon: exact security ASIACRYPT 2023 (2023/775) [V]; tight multi-user (2024/579) [V]; key-blinding means duplex proofs don't apply directly (Lefevre–Mennink SAC 2024) [V].
- Weak-tightness spots [I]: QROM FO for unsalted ML-KEM; FSwA abort-guessing loss.

## Constructions
- Squirrels: closed forgery-vs-key-recovery proof gap to a few bits [V]. Raccoon: probing-model provable masking [V]. Hawk: Module-LIP, newer assumption [V]. Falcon: attack-based estimates (BKZ β≈411 for Falcon-512), sampler is the weak link (2023/224) [V]. Hash-based: size/time tradeoff improvements (2025/889, 2025/2236) [V]; proofs already tight.

## Formal verification
- Barthe et al. CRYPTO 2024 (2024/843): EasyCrypt-verified ML-KEM correctness + IND-CCA in **classical ROM only**; QROM argument not mechanized [V/I]. Fiat-Crypto deployed in BoringSSL/Firefox [V]. libcrux extraction bugs reported Feb 2026 [V]. Verified-proof gaps [I]: no machine-checked QROM ML-KEM/ML-DSA; no verified+provable Ascon/AEGIS impl.

## Deployed hybrids
- X-Wing proven (2024/039) but still an I-D [V]. **RFC 10024 (TLS 1.3 X25519MLKEM768) uses a different, transcript-bound HKDF combiner; no published full reduction of the deployed construction [V combiner; I no-reduction]**.
- PQXDH (USENIX'24): found spec weaknesses saved by impl choices; needs KEM binding property (defined+proved for Kyber); **open problem: dual-use X25519 key for ECDH + XEdDSA** [V].
- iMessage PQ3: Stebila game-based analysis w/ PRF-ODH or ML-KEM assumptions (2024/357) [V]; Tamarin analysis USENIX'25 [V].
- RFC 9955 hybrid signatures: concedes no deployed combiner has satisfactory compositional proof [V].

## AEAD composition
- SIV commitment broken (EC'23, 2023/526) [V]; AEGIS commitment attacks (2023/1495) while RFC 9611 standardizes it [V]; positive committing constructions (2024/928, 2024/1382, 2025/383) [V]; beyond-birthday MRAE work (DENC 2024/550, XOCB, GCM-SST) [V].

## Ranked theorem-level gaps
1. Full reduction for RFC 10024 combiner as deployed (proof engineering, outsized impact)
2. Key-commitment theorem + lower bound for AEGIS/SIV tweak
3. Dual-use-key assumption for PQXDH/X3DH
4. Machine-checked QROM ML-KEM (extend 2024/843) or corrected QROM FSwA for ML-DSA
5. Tight multi-challenge bound for unsalted FO⊥′ (ML-KEM's actual transform)

Sources: eprint 2017/604, 2023/314, 2023/792, 2023/246, 2023/775, 2024/579, 2024/843, 2024/039, 2024/357, 2024/1395, 2023/526, 2023/1495, 2024/928, 2024/1382, 2025/383, 2024/550, 2023/253, 2024/1928, 2023/224, 2025/889, 2025/2236; arXiv:2203.10182; iacr.org/news/item/25129; RFC 8452/9611/9955/10024; usenix.org sec24-bhargavan; symbolic.software blog 2026-02-05; NIST Squirrels/Raccoon specs.
