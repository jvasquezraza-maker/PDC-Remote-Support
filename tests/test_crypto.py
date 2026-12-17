"""Pruebas del módulo de criptografía."""

from __future__ import annotations

import os
import unittest

from pdc_remote_support.crypto import (
    generate_rsa_keypair,
    rsa_encrypt,
    rsa_decrypt,
    serialize_public_key,
    deserialize_public_key,
    generate_session_key,
    fernet_encrypt,
    fernet_decrypt,
    aesgcm_encrypt,
    aesgcm_decrypt,
    hash_sha256,
)


class CryptoTestCase(unittest.TestCase):
    def test_rsa_roundtrip(self):
        private_key, public_key = generate_rsa_keypair()
        pem = serialize_public_key(public_key)
        pub2 = deserialize_public_key(pem)
        plaintext = b"mensaje secreto de prueba"
        ciphertext = rsa_encrypt(pub2, plaintext)
        decrypted = rsa_decrypt(private_key, ciphertext)
        self.assertEqual(decrypted, plaintext)

    def test_fernet_roundtrip(self):
        key = generate_session_key()
        plaintext = b"datos sensibles"
        token = fernet_encrypt(key, plaintext)
        decrypted = fernet_decrypt(key, token)
        self.assertEqual(decrypted, plaintext)

    def test_aesgcm_roundtrip(self):
        key = os.urandom(32)
        plaintext = b"datos cifrados AES-GCM"
        associated = b"metadata"
        data = aesgcm_encrypt(key, plaintext, associated)
        decrypted = aesgcm_decrypt(key, data, associated)
        self.assertEqual(decrypted, plaintext)

    def test_hash_sha256(self):
        h1 = hash_sha256(b"prueba")
        h2 = hash_sha256(b"prueba")
        h3 = hash_sha256(b"otra cosa")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)
        self.assertEqual(len(h1), 64)


if __name__ == "__main__":
    unittest.main()
