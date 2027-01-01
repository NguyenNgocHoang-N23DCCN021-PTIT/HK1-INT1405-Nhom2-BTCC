"""Automated unit tests for Lab 06: Quorum-Based Key-Value Store (Gifford Voting Rules)."""

import unittest

from quorum_store import QuorumKVCluster, validate_gifford_quorum, validate_weighted_quorum


class TestLab06QuorumVoting(unittest.TestCase):
    def test_gifford_inequality_validation(self):
        # Valid configurations on N=5
        self.assertTrue(validate_gifford_quorum(5, 1, 5).valid)   # Read-Heavy
        self.assertTrue(validate_gifford_quorum(5, 3, 3).valid)   # Balanced
        self.assertTrue(validate_gifford_quorum(5, 4, 3).valid)   # Write-Heavy

        # Invalid configurations on N=5
        r_bad_both = validate_gifford_quorum(5, 2, 2)
        self.assertFalse(r_bad_both.valid)
        self.assertFalse(r_bad_both.rule1_rw_ok)
        self.assertFalse(r_bad_both.rule2_ww_ok)

        r_bad_ww = validate_gifford_quorum(5, 4, 2)
        self.assertFalse(r_bad_ww.valid)
        self.assertTrue(r_bad_ww.rule1_rw_ok)
        self.assertFalse(r_bad_ww.rule2_ww_ok)

        # Weighted voting
        self.assertTrue(validate_weighted_quorum([2, 2, 1, 1, 1], vr=3, vw=5)[0])
        self.assertFalse(validate_weighted_quorum([2, 2, 1, 1, 1], vr=2, vw=3)[0])

    def test_read_heavy_balanced_and_write_heavy_overlap(self):
        rh = QuorumKVCluster(5, 1, 5)
        self.assertEqual(rh.write("k", "v1")["status"], "COMMITTED")
        self.assertEqual(rh.read("k", subset=["R5"])["value"], "v1")

        bal = QuorumKVCluster(5, 3, 3)
        self.assertEqual(bal.write("k", "v1", subset=["R1", "R2", "R3"])["status"], "COMMITTED")
        res = bal.read("k", subset=["R3", "R4", "R5"])
        self.assertEqual(res["value"], "v1")
        self.assertEqual(res["winner"], "R3")

        wh = QuorumKVCluster(5, 4, 3)
        self.assertEqual(wh.write("k", "v1", subset=["R1", "R2", "R3"])["status"], "COMMITTED")
        self.assertEqual(wh.read("k", subset=["R2", "R3", "R4", "R5"])["value"], "v1")

    def test_crash_tolerance_boundaries(self):
        bal = QuorumKVCluster(5, 3, 3)
        bal.crash_node("R1")
        bal.crash_node("R2")
        # 2 crashes tolerated on Balanced (3,3)
        self.assertEqual(bal.write("k", "after_2_crashes")["status"], "COMMITTED")
        self.assertEqual(bal.read("k")["value"], "after_2_crashes")

        # 3rd crash exceeds N - NW = 2 -> safely rejected
        bal.crash_node("R3")
        self.assertEqual(bal.write("k", "fail")["status"], "WRITE_QUORUM_FAILED")
        self.assertEqual(bal.read("k")["status"], "READ_QUORUM_FAILED")

        # Read-Heavy (1,5): tolerates 4 read failures, 0 write failures
        rh = QuorumKVCluster(5, 1, 5)
        rh.write("k", "ok")
        rh.crash_node("R1")
        self.assertEqual(rh.read("k")["status"], "OK")
        self.assertEqual(rh.write("k", "blocked")["status"], "WRITE_QUORUM_FAILED")

    def test_invalid_quorum_rejected_strictly_and_causes_stale_read_when_bypassed(self):
        with self.assertRaises(ValueError):
            QuorumKVCluster(5, 2, 2, strict_validation=True)

        bad = QuorumKVCluster(5, 2, 2, strict_validation=False)
        bad.write("k", "fresh", subset=["R1", "R2"])
        stale = bad.read("k", subset=["R4", "R5"])
        self.assertIsNone(stale["value"])
        self.assertEqual(stale["version"], 0)


if __name__ == "__main__":
    unittest.main()
