"""Pruebas del módulo de identidad."""

from __future__ import annotations

import unittest

from pdc_remote_support.identity import generate_machine_id


class IdentityTestCase(unittest.TestCase):
    def test_generate_machine_id_deterministic(self):
        id1 = generate_machine_id()
        id2 = generate_machine_id()
        self.assertEqual(id1, id2)
        self.assertEqual(len(id1), 64)  # SHA-256 hex

    def test_generate_machine_id_non_empty(self):
        mid = generate_machine_id()
        self.assertTrue(len(mid) > 0)


if __name__ == "__main__":
    unittest.main()
