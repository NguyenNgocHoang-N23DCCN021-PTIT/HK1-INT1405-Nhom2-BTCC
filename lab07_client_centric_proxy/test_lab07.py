"""Automated unit & integration tests for Lab 07: Client-Centric Session Proxy."""

import unittest

from proxy_sim import ClientSessionProxy, ReplicaStoreServer


class TestLab07ClientCentricProxy(unittest.TestCase):
    def setUp(self):
        self.s1 = ReplicaStoreServer(0, 3)
        self.s2 = ReplicaStoreServer(1, 3)
        self.s3 = ReplicaStoreServer(2, 3)
        self.replicas = {
            "S1": ("127.0.0.1", self.s1.start()),
            "S2": ("127.0.0.1", self.s2.start()),
            "S3": ("127.0.0.1", self.s3.start()),
        }
        self.proxy = ClientSessionProxy(self.replicas, logger=lambda _: None)

    def tearDown(self):
        for s in (self.s1, self.s2, self.s3):
            s.stop()

    def test_read_your_writes_fetches_missing_writes_to_stale_replica(self):
        self.proxy.write("S1", "Profile Name", "Alice")
        self.assertEqual(self.proxy.v_write, [1, 0, 0])
        self.assertEqual(self.s2.vector_clock, [0, 0, 0])

        val, repaired = self.proxy.read("S2", "Profile Name", enforce_ryw=True, enforce_mr=True)
        self.assertTrue(repaired)
        self.assertEqual(val, "Alice")
        self.assertEqual(self.s2.vector_clock, [1, 0, 0])

    def test_monotonic_reads_prevents_backward_time_on_stale_s3(self):
        other = ClientSessionProxy(self.replicas, logger=lambda _: None)
        other.write("S2", "doc", "v1")
        other.write("S2", "doc", "v2")

        val1, _ = self.proxy.read("S2", "doc")
        self.assertEqual(val1, "v2")
        self.assertEqual(self.proxy.v_read, [0, 2, 0])

        val2, repaired = self.proxy.read("S3", "doc", enforce_ryw=False, enforce_mr=True)
        self.assertTrue(repaired)
        self.assertEqual(val2, "v2")
        self.assertEqual(self.s3.vector_clock, [0, 2, 0])


if __name__ == "__main__":
    unittest.main()
