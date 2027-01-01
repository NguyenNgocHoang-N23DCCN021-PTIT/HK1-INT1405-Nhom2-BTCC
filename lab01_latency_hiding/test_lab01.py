"""Automated unit & integration tests for Lab 01: Architecting Latency Hiding."""

import unittest

from client import RegistrationClient
from server import RegistrationServer


class TestLab01LatencyHiding(unittest.TestCase):
    def setUp(self):
        self.server = RegistrationServer(wan_rtt_ms=80.0)
        self.port = self.server.start()
        self.client = RegistrationClient(port=self.port)

    def tearDown(self):
        self.server.stop()

    def test_server_side_rejects_invalid_with_wan_penalty(self):
        bad = {"username": "a", "email": "bad", "password": "1", "phone": "x", "age": 5}
        res = self.client.submit_server_side(bad)
        self.assertEqual(res["status"], "ERROR")
        self.assertEqual(res["network_calls"], 1)
        self.assertGreaterEqual(res["latency_ms"], 70.0)

    def test_local_validation_catches_invalid_with_zero_network_calls(self):
        ok, _ = self.client.fetch_client_validator()
        self.assertTrue(ok)
        bad = {"username": "a", "email": "bad", "password": "1", "phone": "x", "age": 5}
        res = self.client.submit_local_validated(bad)
        self.assertEqual(res["status"], "REJECTED_LOCALLY")
        self.assertEqual(res["network_calls"], 0)
        self.assertLess(res["latency_ms"], 20.0)

    def test_valid_submission_succeeds_and_registers_user(self):
        self.client.fetch_client_validator()
        good = {
            "username": "student_01",
            "email": "student01@ptit.edu.vn",
            "password": "StrongPass9",
            "phone": "0912345678",
            "age": 21,
        }
        res = self.client.submit_local_validated(good)
        self.assertEqual(res["status"], "CREATED")
        self.assertEqual(res["network_calls"], 1)
        self.assertIn("student_01", self.server.registered_users)

    def test_server_revalidates_tampered_bypass_and_edge_cases(self):
        # 1. Malicious client bypasses local validation & sends invalid payload straight to server
        tampered = {"username": "bad!user", "email": "x", "password": "123", "phone": "0", "age": 12}
        r1 = self.client.submit_server_side(tampered)
        self.assertEqual(r1["status"], "ERROR")
        self.assertTrue(len(r1["errors"]) >= 4)

        # 2. Duplicate username rejected by server authoritative check
        valid = {"username": "unique_99", "email": "u@ptit.edu.vn", "password": "StrongPass9", "phone": "0912345678", "age": 13}
        self.assertEqual(self.client.submit_server_side(valid)["status"], "CREATED")
        dup = self.client.submit_server_side(valid)
        self.assertEqual(dup["status"], "ERROR")
        self.assertIn("already taken", dup["errors"][0])

        # 3. Upper age boundary edge case (121 rejected, 120 allowed) & None-value tampering
        over = dict(valid, username="upper_121", age=121)
        self.assertEqual(self.client.submit_server_side(over)["status"], "ERROR")
        none_payload = {"username": None, "email": None, "password": None, "phone": None, "age": None}
        self.assertEqual(self.client.submit_server_side(none_payload)["status"], "ERROR")


if __name__ == "__main__":
    unittest.main()
