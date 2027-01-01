"""Automated unit & integration tests for Lab 03: Logical Clock Simulator."""

import queue
import unittest

from simulator import (
    LogicalClockWorker,
    run_simulation,
    vc_concurrent,
    vc_happens_before,
)


class TestLab03LogicalClocks(unittest.TestCase):
    def test_vector_causality_and_concurrency_operators(self):
        # Canonical causality & concurrency verification vectors (a -> b, a || c)
        va, vb, vc = [2, 1, 3], [3, 1, 4], [2, 2, 2]
        self.assertTrue(vc_happens_before(va, vb))
        self.assertFalse(vc_concurrent(va, vb))
        self.assertTrue(vc_concurrent(va, vc))
        self.assertFalse(vc_happens_before(va, vc))

    def test_lamport_and_vector_merge_and_conflict_detection(self):
        in_q = {i: queue.Queue() for i in range(3)}
        out_q = queue.Queue()
        w = [LogicalClockWorker(i, 3, in_q, out_q) for i in range(3)]

        w[0].local_event()
        self.assertEqual(w[0].lamport_clock, 1)
        self.assertEqual(w[0].vector_clock, [1, 0, 0])

        w[0].send_event(1)
        self.assertEqual(w[0].lamport_clock, 2)
        self.assertEqual(w[0].vector_clock, [2, 0, 0])

        w[1].recv_event(in_q[1].get())
        self.assertEqual(w[1].lamport_clock, 3)
        self.assertEqual(w[1].vector_clock, [2, 1, 0])

        w[2].local_event()
        self.assertEqual(w[2].vector_clock, [0, 0, 1])

        w[1].send_event(2)
        _, conflict_ev = w[2].recv_event(in_q[2].get())
        self.assertIsNotNone(conflict_ev)
        self.assertEqual(w[2].lamport_clock, 5)
        self.assertEqual(w[2].vector_clock, [2, 2, 2])

    def test_multithreaded_simulation_completes_cleanly(self):
        events, final_clocks = run_simulation(num_steps=10, seed=7)
        self.assertGreater(len(events), 20)
        for pid in range(3):
            lc, vc = final_clocks[pid]
            self.assertGreater(lc, 0)
            self.assertGreaterEqual(lc, sum(vc) // 3)


if __name__ == "__main__":
    unittest.main()
