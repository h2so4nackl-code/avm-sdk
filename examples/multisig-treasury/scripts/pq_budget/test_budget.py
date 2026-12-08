import copy
import json
from pathlib import Path
import unittest

from check import compare, ROLES

EVIDENCE = Path(__file__).resolve().parents[2] / "evidence/pq_budget"

class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.ref = json.loads((EVIDENCE / "reference.json").read_text())
        self.policy = json.loads((EVIDENCE / "policy.json").read_text())

    def failing(self, candidate, policy=None):
        rows = compare(candidate, self.ref, self.policy if policy is None else policy)
        return {(r["role"], r["check"]) for r in rows if not r["pass"]}

    def test_reference(self):
        self.assertEqual(self.failing(self.ref), set())

    def test_strict_memory_control_only(self):
        strict = self.policy | {"minimum_memory_headroom_percent": 100}
        self.assertEqual(self.failing(self.ref, strict), {(r, "memory_headroom_percent") for r in ROLES})

    def test_message_growth(self):
        candidate = copy.deepcopy(self.ref)
        candidate["max_decoded_hex_args_bytes"] += 1
        candidate["roles"]["treasury"]["max_guest_input_bytes"] += 1
        self.assertEqual(self.failing(candidate), {("journey", "max_decoded_hex_args_bytes"),
                                                  ("treasury", "max_guest_input_bytes")})

    def test_fuel_increase(self):
        candidate = copy.deepcopy(self.ref)
        candidate["roles"]["payee"]["max_reported_fuel"] *= 2
        self.assertEqual(self.failing(candidate), {("payee", "max_guest_fuel")})

    def test_memory_growth(self):
        candidate = copy.deepcopy(self.ref)
        candidate["roles"]["payee"]["peak_linear_bytes"] += 65536
        self.assertEqual(self.failing(candidate), {("payee", "peak_linear_memory_bytes")})

    def test_cannot_inflate_memory_cap(self):
        candidate = copy.deepcopy(self.ref)
        candidate["roles"]["payee"]["declared_max_bytes"] *= 2
        with self.assertRaisesRegex(ValueError, "declared memory cap"):
            self.failing(candidate)

    def test_different_journey_is_incomparable(self):
        candidate = copy.deepcopy(self.ref)
        candidate["call_methods"]["wallet.send"] -= 1
        with self.assertRaisesRegex(ValueError, "call_methods"):
            self.failing(candidate)

    def test_different_profile_is_incomparable(self):
        with self.assertRaisesRegex(ValueError, "profile_sha256"):
            self.failing(self.ref | {"profile_sha256": "0"*64})
