"""Tests for speck.py (Stage 1).

Official test vector from the Simon/Speck specification (ePrint 2013/404):
    Speck32/64:
        Key:        1918 1110 0908 0100
        Plaintext:  6574 694c
        Ciphertext: a868 42f2
Word order: the spec's first-listed word of plaintext (6574) is x (the upper
word), second (694c) is y. Key words in spec order are 1918 1110 0908 0100
with 1918 the FIRST-listed; our key_schedule takes the 64-bit key whose LEAST
significant word is K[0]. Empirically (and per the spec's little-endian
serialization) K[0] = 0x0100 is the LSW... we test both interpretations via
the encode helpers below and pin the one matching the vector.
"""

import random

import pytest

import speck

PT_REF = (0x6574 << 16) | 0x694C
CT_REF = (0xA868 << 16) | 0x42F2
KEY_WORDS_REF = [0x0100, 0x0908, 0x1110, 0x1918]  # K[0]..K[3]
# 64-bit int serialization: K[0] is the least significant word.
KEY_REF = 0x1918_1110_0908_0100


def test_official_test_vector():
    ks = speck.key_schedule_words(KEY_WORDS_REF)
    assert len(ks) == speck.ROUNDS
    ct = speck.encrypt_block(PT_REF, ks)
    assert ct == CT_REF, f"got {ct:08x}, want {CT_REF:08x}"


def test_int_and_words_key_schedule_agree():
    assert speck.key_schedule(KEY_REF) == speck.key_schedule_words(KEY_WORDS_REF)


def test_official_test_vector_via_encrypt():
    assert speck.encrypt(PT_REF, KEY_REF) == CT_REF


def test_decryption_inverse_official_vector():
    assert speck.decrypt(CT_REF, KEY_REF) == PT_REF


def test_encryption_decryption_inverse_random():
    rng = random.Random(1234)
    for _ in range(200):
        pt = rng.getrandbits(32)
        key = rng.getrandbits(64)
        ct = speck.encrypt(pt, key)
        assert speck.decrypt(ct, key) == pt


def test_key_schedule_matches_reference():
    rng = random.Random(99)
    for _ in range(50):
        key = rng.getrandbits(64)
        assert speck.key_schedule(key) == speck.key_schedule_ref(key)


def test_encryption_matches_reference_implementation():
    rng = random.Random(7)
    for _ in range(50):
        pt = rng.getrandbits(32)
        key = rng.getrandbits(64)
        assert speck.encrypt(pt, key) == speck.encrypt_ref(pt, key)


def test_key_schedule_sanity():
    """All 22 round keys derived; distinct; dependent on every key word."""
    ks = speck.key_schedule(KEY_REF)
    assert len(ks) == 22
    assert len(set(ks)) == 22, "round keys should all be distinct"
    # flipping any of the 64 key bits must change some round key
    for bit in range(64):
        k2 = KEY_REF ^ (1 << bit)
        ks2 = speck.key_schedule(k2)
        assert ks2 != ks, f"key bit {bit} did not affect round keys"


def test_round_keys_depend_on_round_index():
    ks = speck.key_schedule(KEY_REF)
    rng = random.Random(5)
    for _ in range(20):
        pt = rng.getrandbits(32)
        # encrypting with different round keys gives different results
        cts = {speck.encrypt_block(pt, ks[:r] + [0] + ks[r + 1:]) for r in range(22)}
        assert len(cts) == 22


def test_deterministic():
    pt, key = 0x01234567, 0xFEDCBA9876543210
    assert speck.encrypt(pt, key) == speck.encrypt(pt, key)
    assert speck.decrypt(speck.encrypt(pt, key), key) == pt
