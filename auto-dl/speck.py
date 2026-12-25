"""speck.py -- Exact Speck32/64 block cipher (encryption, decryption, key schedule).

Follows the official Simon/Speck specification (Beaulieu, Shors, Smith,
Treatman-Clark, Weeks, Wingers, "The Simon and Speck Families of Lightweight
Block Ciphers", IACR ePrint 2013/404).  Speck32/64 parameters:

    word size n = 16 bits
    block size 2n = 32 bits (two 16-bit words: upper word x, lower word y)
    key size    64 bits  (m = 4 key words)
    rounds      T = 22
    rotation amounts alpha = 7 (right), beta = 2 (left)

Round function (encryption round, with round key k):
    x' = k XOR (ROR(x, alpha) + y) mod 2^n
    y' = x' XOR ROL(y, beta)

Key schedule (m = 4).  It reuses the round function structure with the round
counter as the injected constant: with k_0 = K[0], l_0..l_{m-2} = K[1..m-2+1]:
    l_{i+m-1} = i XOR (ROR(l_i, alpha) + k_i) mod 2^n
    k_{i+1}   = l_{i+m-1} XOR ROL(k_i, beta)
Round key for round r is k_r (r = 0..T-1).

Serialization: a 32-bit block int is (x << 16) | y where x is the FIRST-listed
16-bit word of the spec's test vector (x = 0x6574 for plaintext 6574 694c).
A 64-bit key int is serialized with K[0] as the LEAST significant word: for
key 1918 1110 0908 0100 (spec notation), K[0] = 0x0100, so the int is
0x1918_1110_0908_0100 itself.  Both conventions are pinned down by the
official test vector in test_speck.py:

    key 0x1918111009080100, plaintext 0x6574694c -> ciphertext 0xa86842f2
"""

from __future__ import annotations

N_BITS = 16          # word size
MASK = (1 << N_BITS) - 1
ALPHA = 7            # right rotation amount
BETA = 2             # left rotation amount
ROUNDS = 22          # Speck32/64
M_KEY = 4            # number of key words (64-bit key)


def ror(x: int, r: int = ALPHA) -> int:
    """Rotate a 16-bit word right by r bits."""
    r %= N_BITS
    return ((x >> r) | (x << (N_BITS - r))) & MASK


def rol(x: int, r: int = BETA) -> int:
    """Rotate a 16-bit word left by r bits."""
    r %= N_BITS
    return ((x << r) | (x >> (N_BITS - r))) & MASK


def key_schedule(key: int) -> list[int]:
    """Derive the 22 round keys from the 64-bit master key (K[0] = LSW).

    Returns a list of 22 ints, round key for round r at index r.
    """
    if not 0 <= key < (1 << 64):
        raise ValueError("key must fit in 64 bits")
    return key_schedule_words([(key >> (16 * i)) & MASK for i in range(M_KEY)])


def key_schedule_words(key_words: list[int]) -> list[int]:
    """Key schedule from the key words [K[0], K[1], K[2], K[3]] in order."""
    if len(key_words) != M_KEY:
        raise ValueError(f"Speck32/64 key has {M_KEY} words")
    if not all(0 <= w <= MASK for w in key_words):
        raise ValueError("key words must be 16-bit")
    ks = [key_words[0]]
    l = list(key_words[1:])
    for i in range(ROUNDS - 1):
        li_new = ((ror(l[i]) + ks[i]) & MASK) ^ i
        ks.append(li_new ^ rol(ks[i]))
        l.append(li_new)
    return ks


def _round(x: int, y: int, k: int) -> tuple[int, int]:
    x = k ^ ((ror(x) + y) & MASK)
    y = x ^ rol(y)
    return x, y


def encrypt_block(block: int, round_keys: list[int]) -> int:
    """Encrypt one 32-bit block with the given round keys.

    block = (x << 16) | y  (x is the spec's first-listed 16-bit word).
    """
    if not 0 <= block < (1 << 32):
        raise ValueError("block must fit in 32 bits")
    x = (block >> 16) & MASK
    y = block & MASK
    for k in round_keys:
        x, y = _round(x, y, k)
    return (x << 16) | y


def decrypt_block(block: int, round_keys: list[int]) -> int:
    """Decrypt one 32-bit block (exact inverse of encrypt_block)."""
    if not 0 <= block < (1 << 32):
        raise ValueError("block must fit in 32 bits")
    if len(round_keys) != ROUNDS:
        raise ValueError(f"need exactly {ROUNDS} round keys")
    x = (block >> 16) & MASK
    y = block & MASK
    for k in reversed(round_keys):
        # inverse of: x' = k ^ (ror(x)+y); y' = x' ^ rol(y)
        y = ror(x ^ y, BETA)
        x = rol(((x ^ k) - y) & MASK, ALPHA)
    return (x << 16) | y


def encrypt(plaintext: int, key: int) -> int:
    """Encrypt a 32-bit plaintext block under the 64-bit key."""
    return encrypt_block(plaintext, key_schedule(key))


def decrypt(ciphertext: int, key: int) -> int:
    """Decrypt a 32-bit ciphertext block under the 64-bit key."""
    return decrypt_block(ciphertext, key_schedule(key))


# ---------------------------------------------------------------------------
# Reference implementation: an independent, deliberately naive bit-sliced
# version used only to cross-check the word-oriented implementation above.

def _add_ref(a: int, b: int) -> int:
    """Bit-by-bit ripple-carry addition mod 2^16 (no native + on words)."""
    carry = 0
    out = 0
    for i in range(N_BITS):
        ai = (a >> i) & 1
        bi = (b >> i) & 1
        s = ai ^ bi ^ carry
        carry = (ai & bi) | (ai & carry) | (bi & carry)
        out |= s << i
    return out


def _ror_ref(x: int, r: int) -> int:
    return ((x >> r) | (x << (N_BITS - r))) & MASK


def _rol_ref(x: int, r: int) -> int:
    return ((x << r) | (x >> (N_BITS - r))) & MASK


def encrypt_ref(plaintext: int, key: int) -> int:
    """Reference Speck32/64 encryption (independent implementation)."""
    x = (plaintext >> 16) & MASK
    y = plaintext & MASK
    ks = key_schedule_ref(key)
    for r in range(ROUNDS):
        x = ks[r] ^ _add_ref(_ror_ref(x, ALPHA), y)
        y = x ^ _rol_ref(y, BETA)
    return (x << 16) | y


def key_schedule_ref(key: int) -> list[int]:
    """Reference key schedule (independent of key_schedule)."""
    ks = [key & MASK]
    l = [(key >> (16 * (i + 1))) & MASK for i in range(M_KEY - 1)]
    for i in range(ROUNDS - 1):
        li = i ^ _add_ref(_ror_ref(l[i], ALPHA), ks[i])
        ks.append(li ^ _rol_ref(ks[i], BETA))
        l.append(li)
    return ks
